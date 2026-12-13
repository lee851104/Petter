"""地端推論器：載入 Colab Pro 訓練匯出的兩種地端 LoRA 模型，回傳與 predictor.py 完全相容的 JSON 格式。

支援兩種地端架構（解壓縮 Colab 產出的 `petter_local_models_and_report.zip` 至 `models/`）：
1. `Siglip2LoraPredictor`（預設目錄 `models/siglip2_lora_intake`）：
   - Stage 1：`YOLO11n` 偵測犬貓數量與真實 `bbox: [x, y, w, h]` 並裁切鐵籠背景
   - Stage 2：`SigLIP2` + LoRA + 種類條件化多任務分類頭 + Temperature Scaling 信心校準
   - 特色：無獨顯純 CPU 筆電亦可 0.15~0.3 秒離線完成推論
2. `QwenVLLoraPredictor`（預設目錄 `models/qwen25_vl_lora_intake`）：
   - `Qwen2.5-VL-3B-Instruct` + 視覺/語言雙層 LoRA + 候選 Token Logits 機率抽取 + Temperature Scaling
   - 特色：支援 `include_description=True` 額外生成一句話毛孩外觀特色摘要（供認養卡與久待故事使用）
"""
from __future__ import annotations

import io
import json
import math
import os
import time
from typing import Any

from labels import AGE, COAT, EAR_TIP, FIELDS, KIND, SIZE

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(HERE, "models")
DEFAULT_SIGLIP_DIR = os.path.join(MODELS_DIR, "siglip2_lora_intake")
DEFAULT_QWEN_DIR = os.path.join(MODELS_DIR, "qwen25_vl_lora_intake")

KIND_LIST = list(KIND.keys())
COAT_LIST = list(COAT.keys())
AGE_LIST = list(AGE.keys())
SIZE_LIST = list(SIZE.keys())
EAR_LIST = list(EAR_TIP.keys())
EVAL_FIELDS = ["kind", "coat", "age", "size"]


def _select_device() -> tuple[str, Any]:
    import torch

    if torch.cuda.is_available():
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        return "cuda", dtype
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps", torch.float16
    return "cpu", torch.float32


def _softmax_np(z, temperature: float = 1.0):
    import numpy as np

    scaled = np.asarray(z, dtype=np.float64) / max(float(temperature), 1e-4)
    scaled = scaled - scaled.max()
    ex = np.exp(scaled)
    return ex / ex.sum()


class _YoloCropper:
    """封裝 YOLO11n 貓犬偵測框與比例特徵抽取。"""

    def __init__(self, weights: str = "yolo11n.pt"):
        from ultralytics import YOLO

        self.yolo = YOLO(weights)

    def detect_and_crop(self, img_pil):
        w, h = img_pil.size
        res = self.yolo.predict(img_pil, classes=[15, 16], conf=0.22, verbose=False)[0]
        boxes = res.boxes
        if boxes is None or len(boxes) == 0:
            return 0, None, [0.5, 0.5, 1.0, 1.0, 1.0, round(w / max(h, 1), 3)], img_pil

        xyxy = boxes.xyxy.cpu().numpy()
        count = int(len(xyxy))
        best_idx, best_score = 0, -1.0
        for idx, (x1, y1, x2, y2) in enumerate(xyxy):
            bw, bh = max(x2 - x1, 1.0), max(y2 - y1, 1.0)
            cx, cy = (x1 + x2) / 2.0 / w, (y1 + y2) / 2.0 / h
            dist = math.hypot(cx - 0.5, cy - 0.5)
            score = (bw * bh) * (1.0 - 0.35 * dist)
            if score > best_score:
                best_score, best_idx = score, idx

        x1, y1, x2, y2 = xyxy[best_idx]
        bw, bh = x2 - x1, y2 - y1
        bbox = [int(round(x1)), int(round(y1)), int(round(bw)), int(round(bh))]
        feats = [
            float(((x1 + x2) / 2.0) / w),
            float(((y1 + y2) / 2.0) / h),
            float(bw / w),
            float(bh / h),
            float((bw * bh) / max(w * h, 1)),
            float(bw / max(bh, 1.0)),
        ]
        pad = 0.15 * max(bw, bh)
        cx1, cy1 = max(0, int(x1 - pad)), max(0, int(y1 - pad))
        cx2, cy2 = min(w, int(x2 + pad)), min(h, int(y2 + pad))
        return count, bbox, feats, img_pil.crop((cx1, cy1, cx2, cy2))


def _build_multitask_heads(hidden_dim: int):
    import torch
    import torch.nn as nn

    class MultiTaskHeads(nn.Module):
        def __init__(self, d: int):
            super().__init__()
            self.drop = nn.Dropout(0.15)
            self.head_kind = nn.Linear(d, len(KIND_LIST))
            self.head_coat = nn.Sequential(nn.Linear(d + 2, 256), nn.GELU(), nn.Dropout(0.15), nn.Linear(256, len(COAT_LIST)))
            self.head_age = nn.Sequential(nn.Linear(d + 2 + 6, 128), nn.GELU(), nn.Dropout(0.15), nn.Linear(128, len(AGE_LIST)))
            self.head_size = nn.Sequential(nn.Linear(d + 2 + 6, 128), nn.GELU(), nn.Dropout(0.15), nn.Linear(128, len(SIZE_LIST)))
            self.head_ear = nn.Linear(d, len(EAR_LIST))

        def forward(self, feat: torch.Tensor, bbox_feats: torch.Tensor):
            feat = self.drop(feat.float())
            bf = bbox_feats.float()
            l_kind = self.head_kind(feat)
            p_kind = torch.softmax(l_kind, dim=-1)
            l_coat = self.head_coat(torch.cat([feat, p_kind], dim=-1))
            l_age = self.head_age(torch.cat([feat, p_kind, bf], dim=-1))
            l_size = self.head_size(torch.cat([feat, p_kind, bf], dim=-1))
            l_ear = self.head_ear(feat)
            return {"kind": l_kind, "coat": l_coat, "age": l_age, "size": l_size, "ear_tip": l_ear}

    return MultiTaskHeads(hidden_dim)


class Siglip2LoraPredictor:
    """方案 A：YOLO11n + SigLIP2-LoRA 地端高速判讀器。"""

    def __init__(self, model_dir: str = DEFAULT_SIGLIP_DIR):
        import torch
        from peft import PeftModel
        from transformers import AutoImageProcessor, AutoModel

        meta_path = os.path.join(model_dir, "meta.json")
        if not os.path.exists(meta_path):
            raise FileNotFoundError(
                f"找不到方案 A 權重：{meta_path}。請先在 Colab 執行訓練並將匯出的 zip 解壓縮至 {MODELS_DIR}。"
            )
        with open(meta_path, encoding="utf-8") as f:
            self.meta = json.load(f)

        self.model_dir = model_dir
        self.device, self.dtype = _select_device()
        self.base_id = self.meta["base_model"]
        self.model = f"siglip2-lora ({os.path.basename(self.base_id)})"
        self.temperatures = self.meta.get("temperatures", {})
        self.thresholds = self.meta.get("thresholds", {})
        self.has_ear_head = bool(self.meta.get("ear_tip_trained", False))

        proc_dir = os.path.join(model_dir, "processor")
        self.processor = AutoImageProcessor.from_pretrained(proc_dir if os.path.exists(proc_dir) else self.base_id)

        full_model = AutoModel.from_pretrained(self.base_id, torch_dtype=self.dtype)
        vision_base = getattr(full_model, "vision_model", full_model)
        del full_model

        adapter_dir = os.path.join(model_dir, "lora_adapter")
        self.backbone = PeftModel.from_pretrained(vision_base, adapter_dir).to(self.device)
        self.backbone.eval()

        self.heads = _build_multitask_heads(int(self.meta["hidden_dim"]))
        self.heads.load_state_dict(torch.load(os.path.join(model_dir, "heads.pt"), map_location="cpu"))
        self.heads.to(self.device)
        self.heads.eval()

        self.cropper = _YoloCropper()

    def predict_bytes(self, image: bytes, **_kwargs) -> dict:
        import torch
        from PIL import Image

        t0 = time.perf_counter()
        img = Image.open(io.BytesIO(image)).convert("RGB")
        yolo_cnt, bbox, feats, crop = self.cropper.detect_and_crop(img)

        pv = self.processor(images=crop, return_tensors="pt")["pixel_values"].to(self.device, dtype=self.dtype)
        bf = torch.tensor([feats], dtype=torch.float32, device=self.device)

        with torch.no_grad():
            out = self.backbone(pixel_values=pv)
            feat = out.pooler_output if getattr(out, "pooler_output", None) is not None else out.last_hidden_state.mean(dim=1)
            logits_dict = self.heads(feat, bf)

        fields, need_confirm = {}, []
        for field, opts_dict in FIELDS.items():
            opts = list(opts_dict.keys())
            z = logits_dict[field][0].cpu().numpy()
            raw_p = _softmax_np(z, 1.0)
            cal_p = _softmax_np(z, self.temperatures.get(field, 1.0))
            best_i = int(cal_p.argmax())
            code = opts[best_i]
            conf = round(float(cal_p[best_i]), 4)
            ranked = sorted(enumerate(cal_p), key=lambda x: -x[1])[:3]
            fields[field] = {
                "value": opts_dict[code],
                "code": code,
                "confidence": conf,
                "raw_confidence": round(float(raw_p[best_i]), 4),
                "top3": [[opts_dict[opts[i]], round(float(p), 4)] for i, p in ranked],
            }
            th = self.thresholds.get(field, 0.85)
            if conf < th:
                need_confirm.append(field)

        if not self.has_ear_head and "ear_tip" not in need_confirm:
            need_confirm.append("ear_tip")
        if fields["kind"]["code"] == "dog":
            fields["ear_tip"] = {"value": "不適用", "code": "hidden", "confidence": 1.0, "top3": []}
            if "ear_tip" in need_confirm:
                need_confirm.remove("ear_tip")

        animal_count = yolo_cnt if yolo_cnt >= 1 else (1 if fields["kind"]["confidence"] >= 0.7 else 0)
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        return {
            "detected": animal_count >= 1,
            "animal_count": animal_count,
            "bbox": bbox,
            "fields": fields,
            "need_confirm": need_confirm,
            "backend": "siglip2",
            "device": self.device,
            "latency_ms": latency_ms,
            "model_version": f"intake-v1A-local (YOLO11n + {self.model}, {self.device})",
        }

    def predict_url(self, url: str, cache_dir: str | None = None) -> dict:
        from predictor import fetch_image

        return self.predict_bytes(fetch_image(url, cache_dir))


class QwenVLLoraPredictor:
    """方案 B：Qwen2.5-VL-3B-Instruct LoRA 地端多模態判讀器（支援外觀描述生成）。"""

    def __init__(self, model_dir: str = DEFAULT_QWEN_DIR):
        from peft import PeftModel
        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

        meta_path = os.path.join(model_dir, "meta.json")
        if not os.path.exists(meta_path):
            raise FileNotFoundError(
                f"找不到方案 B 權重：{meta_path}。請先在 Colab 執行訓練並將匯出的 zip 解壓縮至 {MODELS_DIR}。"
            )
        with open(meta_path, encoding="utf-8") as f:
            self.meta = json.load(f)

        self.model_dir = model_dir
        self.device, self.dtype = _select_device()
        self.base_id = self.meta["base_model"]
        self.model = f"qwen25-vl-lora ({os.path.basename(self.base_id)})"
        self.prompt = self.meta["prompt"]
        self.temperatures = self.meta.get("temperatures", {})
        self.thresholds = self.meta.get("thresholds", {})

        proc_dir = os.path.join(model_dir, "processor")
        self.processor = AutoProcessor.from_pretrained(proc_dir if os.path.exists(proc_dir) else self.base_id)
        load_kw = dict(torch_dtype=self.dtype, device_map=self.device)
        try:
            base_model = Qwen2_5_VLForConditionalGeneration.from_pretrained(self.base_id, use_kernels=False, **load_kw)
        except TypeError:
            base_model = Qwen2_5_VLForConditionalGeneration.from_pretrained(self.base_id, **load_kw)
        self.vlm = PeftModel.from_pretrained(base_model, os.path.join(model_dir, "lora_adapter"))
        self.vlm.eval()

        tok = self.processor.tokenizer
        self.cand_token_ids: dict[str, dict[str, int]] = {}
        quote_only = tok.encode('"', add_special_tokens=False)
        for field in EVAL_FIELDS:
            self.cand_token_ids[field] = {}
            for code in FIELDS[field].keys():
                ids_q = tok.encode(f'"{code}', add_special_tokens=False)
                if len(ids_q) > len(quote_only) and ids_q[: len(quote_only)] == quote_only:
                    tid = ids_q[len(quote_only)]
                else:
                    tid = tok.encode(code, add_special_tokens=False)[0]
                self.cand_token_ids[field][code] = tid

        try:
            self.cropper = _YoloCropper()
        except Exception:
            self.cropper = None

    def _describe_pet(self, img_pil) -> str:
        import torch

        desc_prompt = "請用繁體中文以一句話（25字以內）溫暖描述這隻毛孩的外觀特徵，供收容所認養小卡使用，不要推測看不見的資訊。"
        msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": desc_prompt}]}]
        txt = self.processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = self.processor(text=[txt], images=[img_pil], return_tensors="pt").to(self.device)
        # 用 base model 原始對話能力生成自然描述（暫時停用 JSON LoRA adapter）
        with torch.no_grad(), self.vlm.disable_adapter():
            gen_ids = self.vlm.generate(**inputs, max_new_tokens=48, do_sample=False)
        out_ids = gen_ids[0][inputs["input_ids"].shape[1] :]
        return self.processor.tokenizer.decode(out_ids, skip_special_tokens=True).strip()

    def predict_bytes(self, image: bytes, include_description: bool = False) -> dict:
        import numpy as np
        import torch
        from PIL import Image

        t0 = time.perf_counter()
        img_full = Image.open(io.BytesIO(image)).convert("RGB")
        yolo_cnt, bbox = 1, None
        if self.cropper is not None:
            cnt, bbox, _, _ = self.cropper.detect_and_crop(img_full)
            if cnt >= 1:
                yolo_cnt = cnt

        img = img_full.copy()
        img.thumbnail((448, 448))
        msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": self.prompt}]}]
        prompt_txt = self.processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = self.processor(text=[prompt_txt], images=[img], return_tensors="pt").to(self.device)

        with torch.no_grad():
            gen = self.vlm.generate(
                **inputs,
                max_new_tokens=64,
                do_sample=False,
                return_dict_in_generate=True,
                output_scores=True,
            )

        tok = self.processor.tokenizer
        gen_ids = gen.sequences[0][inputs["input_ids"].shape[1] :]
        pieces = [tok.decode([int(tid)]) for tid in gen_ids]
        full_str = "".join(pieces)
        try:
            s, e = full_str.find("{"), full_str.rfind("}")
            parsed = json.loads(full_str[s : e + 1]) if s >= 0 and e > s else {}
        except Exception:
            parsed = {}

        starts, pos = [], 0
        for pc in pieces:
            starts.append(pos)
            pos += len(pc)

        fields, need_confirm = {}, []
        for field in EVAL_FIELDS:
            opts_dict = FIELDS[field]
            opts = list(opts_dict.keys())
            val = parsed.get(field, opts[0])
            if val not in opts:
                val = opts[0]
            key_at = full_str.find(f'"{field}"')
            val_at = full_str.find(f'"{val}', key_at + len(field) + 2) + 1 if key_at >= 0 else -1
            step_idx = None
            if val_at > 0:
                cands = [i for i, st in enumerate(starts) if st <= val_at < st + max(len(pieces[i]), 1)]
                if cands and cands[-1] < len(gen.scores):
                    step_idx = cands[-1]
                    if pieces[step_idx].strip() == '"' and step_idx + 1 < len(gen.scores):
                        step_idx += 1
            if step_idx is not None:
                vocab_logits = gen.scores[step_idx][0].float().cpu().numpy()
                z = np.array([vocab_logits[self.cand_token_ids[field][c]] for c in opts], dtype=np.float32)
            else:
                z = np.zeros(len(opts), dtype=np.float32)
                z[opts.index(val)] = 3.0

            raw_p = _softmax_np(z, 1.0)
            cal_p = _softmax_np(z, self.temperatures.get(field, 1.0))
            best_i = int(cal_p.argmax())
            code = opts[best_i]
            conf = round(float(cal_p[best_i]), 4)
            ranked = sorted(enumerate(cal_p), key=lambda x: -x[1])[:3]
            fields[field] = {
                "value": opts_dict[code],
                "code": code,
                "confidence": conf,
                "raw_confidence": round(float(raw_p[best_i]), 4),
                "top3": [[opts_dict[opts[i]], round(float(p), 4)] for i, p in ranked],
            }
            if conf < self.thresholds.get(field, 0.85):
                need_confirm.append(field)

        if fields["kind"]["code"] == "dog":
            fields["ear_tip"] = {"value": "不適用", "code": "hidden", "confidence": 1.0, "top3": []}
        else:
            fields["ear_tip"] = {"value": "看不到", "code": "hidden", "confidence": 0.5, "top3": [["否", 0.5], ["是", 0.5]]}
            need_confirm.append("ear_tip")

        description = self._describe_pet(img) if include_description else None
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        resp = {
            "detected": yolo_cnt >= 1,
            "animal_count": yolo_cnt,
            "bbox": bbox,
            "fields": fields,
            "need_confirm": need_confirm,
            "backend": "qwenvl",
            "device": self.device,
            "latency_ms": latency_ms,
            "model_version": f"intake-v1B-local ({self.model}, {self.device})",
        }
        if description:
            resp["description"] = description
        return resp

    def predict_url(self, url: str, cache_dir: str | None = None) -> dict:
        from predictor import fetch_image

        return self.predict_bytes(fetch_image(url, cache_dir))


def available_local_backends() -> dict[str, bool]:
    return {
        "siglip2": os.path.exists(os.path.join(DEFAULT_SIGLIP_DIR, "meta.json")),
        "qwenvl": os.path.exists(os.path.join(DEFAULT_QWEN_DIR, "meta.json")),
    }


def create_predictor(backend: str = "auto", model_dir: str | None = None):
    """工廠函式：支援 'auto' | 'siglip2' | 'qwenvl' | 'openai'。"""
    backend = (backend or "auto").strip().lower()
    avail = available_local_backends()
    if backend == "auto":
        if avail["siglip2"]:
            backend = "siglip2"
        elif avail["qwenvl"]:
            backend = "qwenvl"
        else:
            backend = "openai"

    if backend == "siglip2":
        return Siglip2LoraPredictor(model_dir or DEFAULT_SIGLIP_DIR)
    if backend == "qwenvl":
        return QwenVLLoraPredictor(model_dir or DEFAULT_QWEN_DIR)
    if backend == "openai":
        from predictor import Predictor

        return Predictor()
    raise ValueError(f"不支援的 INTAKE_BACKEND: {backend}（請選 auto / siglip2 / qwenvl / openai）")
