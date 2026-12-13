"""推論 API：同時支援三種判讀引擎（可透過環境變數或 API 參數即時切換，供評審現場對照或收容所依硬體選用）。

支援引擎（`INTAKE_BACKEND`）：
- `auto`（預設）：若 `models/siglip2_lora_intake` 已存在則優先使用地端高速版，其次 `qwenvl`，否則退回 `openai`
- `siglip2`：方案 A 地端輕量高速版（`YOLO11n` 偵測裁切 + `SigLIP2-So400M` LoRA，一般無獨顯行政電腦離線秒跑）
- `qwenvl`：方案 B 地端多模態全能版（`Qwen2.5-VL-3B` LoRA，支援 `?describe=true` 額外生成毛孩外觀特色一句話描述）
- `openai`：v0 雲端 API 基準（`gpt-4.1-mini`）

啟動：
    python -m uvicorn server:app --port 8000
呼叫：
    curl -F "file=@cat.jpg" "http://127.0.0.1:8000/predict"
    curl -F "file=@cat.jpg" "http://127.0.0.1:8000/predict?backend=siglip2"
    curl -F "file=@cat.jpg" "http://127.0.0.1:8000/predict?backend=qwenvl&describe=true"
"""
import os
from typing import Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from local_predictors import available_local_backends, create_predictor

MAX_BYTES = 10 * 1024 * 1024
DEFAULT_BACKEND = os.environ.get("INTAKE_BACKEND", "auto").strip().lower()

app = FastAPI(title="收容助手 入所照片判讀（雲端＋雙地端多引擎版）", version="1.0")
# Demo 網頁可能用 file:// 或本機伺服器開啟，所以允許所有來源；這個服務只開在本機
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["POST", "GET"], allow_headers=["*"])

_predictors: dict[str, object] = {}
_active_backend: str = DEFAULT_BACKEND


def _free_other_local_models(keep_backend: str):
    """在 8GB~12GB 顯卡（如 RTX 4060）上切換不同地端模型時，先釋放另一顆模型顯存避免 OOM。"""
    import gc

    removed = False
    for k in list(_predictors.keys()):
        if k != keep_backend and k in ("siglip2", "qwenvl"):
            del _predictors[k]
            removed = True
    if removed:
        gc.collect()
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass


def get_predictor(backend: Optional[str] = None):
    target = (backend or _active_backend or "auto").strip().lower()
    if target not in _predictors:
        if target in ("siglip2", "qwenvl"):
            _free_other_local_models(target)
        _predictors[target] = create_predictor(target)
    return _predictors[target]


@app.get("/health")
def health():
    p = get_predictor()
    return {
        "ok": True,
        "active_backend": _active_backend,
        "model": getattr(p, "model", "unknown"),
        "thresholds": getattr(p, "thresholds", {}),
        "local_models_installed": available_local_backends(),
    }


@app.get("/models")
def list_models():
    """列出給評審或收容所選用的三種部署模式與本機安裝狀態。"""
    local_avail = available_local_backends()
    return {
        "active_backend": _active_backend,
        "profiles": [
            {
                "backend": "siglip2",
                "title": "地端輕量高速版（YOLO11n + SigLIP2-So400M LoRA）",
                "installed": local_avail["siglip2"],
                "recommended_for": "一般公立收容所無獨顯行政電腦、偏遠無網路場域（純 CPU < 0.3s 離線框選＋預填）",
            },
            {
                "backend": "qwenvl",
                "title": "地端多模態全能版（Qwen2.5-VL-3B-Instruct LoRA）",
                "installed": local_avail["qwenvl"],
                "recommended_for": "配備獨立顯卡或 Apple Silicon 主機之收容所（建檔同時生成外觀特色與認養小卡文案）",
            },
            {
                "backend": "openai",
                "title": "雲端零部署基準版（OpenAI gpt-4.1-mini）",
                "installed": bool(os.environ.get("OPENAI_API_KEY")),
                "recommended_for": "初期免硬體快速試辦驗證（需連網，單張約 NT$0.04）",
            },
        ],
    }


@app.post("/switch_backend")
def switch_backend(backend: str = Query(..., description="auto | siglip2 | qwenvl | openai")):
    """不重啟伺服器即時切換預設判讀引擎（方便 Demo Day 現場展示比較）。"""
    global _active_backend
    backend = backend.strip().lower()
    try:
        p = get_predictor(backend)
    except Exception as e:
        raise HTTPException(400, f"切換引擎失敗：{type(e).__name__}: {e}")
    _active_backend = backend
    return {"ok": True, "active_backend": _active_backend, "model": getattr(p, "model", "unknown")}


@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    backend: Optional[str] = Query(None, description="指定單次判讀引擎：siglip2 | qwenvl | openai"),
    describe: bool = Query(False, description="若使用 qwenvl，是否額外生成一句話毛孩外觀描述"),
):
    data = await file.read()
    if not data:
        raise HTTPException(400, "empty file")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "照片超過 10MB")
    try:
        predictor = get_predictor(backend)
        if describe and hasattr(predictor, "predict_bytes"):
            try:
                return predictor.predict_bytes(data, include_description=True)
            except TypeError:
                return predictor.predict_bytes(data)
        return predictor.predict_bytes(data)
    except Exception as e:
        raise HTTPException(502, f"判讀失敗：{type(e).__name__}: {e}")
