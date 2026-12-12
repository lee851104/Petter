"""推論 API。金鑰只放在這台後端的環境變數，網頁不會看到。

啟動：
    python -m uvicorn server:app --port 8000
呼叫：
    curl -F "file=@cat.jpg" http://127.0.0.1:8000/predict
"""
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from predictor import Predictor

MAX_BYTES = 10 * 1024 * 1024

app = FastAPI(title="收容助手 入所照片判讀", version="0.1")
# Demo 網頁可能用 file:// 或本機伺服器開啟，所以允許所有來源；這個服務只開在本機
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["POST", "GET"], allow_headers=["*"])

_predictor = None


def get_predictor():
    global _predictor
    if _predictor is None:
        _predictor = Predictor()
    return _predictor


@app.get("/health")
def health():
    p = get_predictor()
    return {"ok": True, "model": p.model, "thresholds": p.thresholds}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    data = await file.read()
    if not data:
        raise HTTPException(400, "empty file")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "照片超過 10MB")
    try:
        return get_predictor().predict_bytes(data)
    except Exception as e:
        raise HTTPException(502, f"判讀失敗：{type(e).__name__}: {e}")
