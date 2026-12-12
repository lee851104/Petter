"""v0 判讀器：用 OpenAI 視覺模型看照片，回傳交接文件 §3.2 的 JSON。

信心分數不是叫模型「自己說」，而是從輸出 token 的 logprobs 算：
模型輸出某欄位值時，第一個 token 在各候選值上的機率。
（推理型模型不提供 logprobs，所以預設用非推理模型，可用 OPENAI_MODEL 換。）

環境變數：
    OPENAI_API_KEY  必填
    OPENAI_MODEL    選填，預設 gpt-4.1-mini
    IMAGE_DETAIL    選填，low / high / auto，預設 auto
"""
import base64
import json
import math
import os
import ssl
import urllib.request

from openai import OpenAI

import calibration
from labels import FIELDS

if not os.environ.get("OPENAI_API_KEY") and os.name == "nt":
    # 設了使用者環境變數但終端機還沒重開時，直接從 Windows 登錄讀
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as _k:
            os.environ["OPENAI_API_KEY"] = winreg.QueryValueEx(_k, "OPENAI_API_KEY")[0]
    except OSError:
        pass

MODEL = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
DETAIL = os.environ.get("IMAGE_DETAIL", "auto")
MODEL_VERSION = "intake-v0.2"
PROMPT_VERSION = "p3"  # 改提示詞就換版號，評估結果會分開存
HERE = os.path.dirname(os.path.abspath(__file__))
THRESHOLDS_PATH = os.path.join(HERE, "thresholds.json")
DEFAULT_THRESHOLD = 0.8

SYSTEM = """你是台灣動物收容所的入所建檔助手。看照片，判斷畫面中主要那一隻犬或貓的外觀。
規則：
- animal_count：畫面中犬貓的數量（0 表示沒有犬貓）。多隻時只描述最清楚、最靠近鏡頭的那隻。
- coat 花色（選最接近的一個）：
  orange=橘/黃色貓或橘白貓；black=全黑或幾乎全黑；white=全白或米白；
  tabby=有條紋的虎斑（含白底虎斑）；犬只有在全身佈滿細密的深色斑紋（brindle 虎斑犬）時才選 tabby；
  black=全黑，也包含「四眼」黑黃犬（身體大面積黑色，只有眉毛、嘴邊、胸口、四肢是黃褐色）——這種不是虎斑；
  calico=三花（黑橘白三色）；tuxedo=黑白兩色；brown=純棕、咖啡、黃色系、沒有條紋的犬；gray=灰色系。
- age：young=幼犬幼貓（約一歲以下：頭身比例大、四肢短、臉圓、乳牙）；adult=成年（含老年）。
- size：依目前看到的體型（不是預測長大後）。
  犬：small=約 10 公斤以下（可輕鬆單手抱起）；medium=約 10–20 公斤（一般台灣米克斯）；
  large=約 20 公斤以上，或肩高超過成人膝蓋、骨架粗壯。
  貓：一般成貓=small；明顯大隻壯碩（約 6 公斤以上）=medium；large 只用在特別巨大的貓。
- ear_tip：只看貓。左耳或右耳耳尖被剪平（TNR 剪耳標記）=clipped；
  耳朵清楚且完整=intact；是犬、耳朵被遮住或太模糊=hidden。
只依照片可見內容判斷，不要猜測照片看不到的資訊。"""


def _schema():
    props = {"animal_count": {"type": "integer"}}
    for name, opts in FIELDS.items():
        props[name] = {"type": "string", "enum": list(opts.keys())}
    return {
        "name": "intake",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": props,
            "required": list(props.keys()),
            "additionalProperties": False,
        },
    }


def load_thresholds():
    if os.path.exists(THRESHOLDS_PATH):
        with open(THRESHOLDS_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _guess_mime(data: bytes) -> str:
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[:3] == b"GIF":
        return "image/gif"
    return "image/jpeg"


# pet.gov.tw 的憑證缺 Subject Key Identifier，Python 3.13+ 的 VERIFY_X509_STRICT 會拒絕。
# 仍然驗證憑證鏈與主機名稱，只關掉這項嚴格檢查。
_SSL_CTX = ssl.create_default_context()
_SSL_CTX.verify_flags &= ~getattr(ssl, "VERIFY_X509_STRICT", 0)


def fetch_image(url: str, cache_dir: str | None = None) -> bytes:
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)
        path = os.path.join(cache_dir, os.path.basename(url.split("?")[0]))
        if os.path.exists(path):
            with open(path, "rb") as f:
                return f.read()
    req = urllib.request.Request(url, headers={"User-Agent": "intake-model/0.1"})
    with urllib.request.urlopen(req, timeout=30, context=_SSL_CTX) as r:
        data = r.read()
    if cache_dir:
        with open(path, "wb") as f:
            f.write(data)
    return data


def _field_confidences(content: str, token_logprobs, parsed: dict) -> dict:
    """對每個欄位，找到其值開始的 token，把 top_logprobs 換算成各候選值的機率。"""
    # 每個 token 在輸出字串中的起始位置
    starts, pos = [], 0
    for t in token_logprobs:
        starts.append(pos)
        pos += len(t.token)

    result = {}
    for name, opts in FIELDS.items():
        value = parsed[name]
        key_at = content.find(f'"{name}"')
        val_at = content.find(f'"{value}"', key_at) + 1 if key_at >= 0 else -1
        probs = {k: 0.0 for k in opts}
        if val_at > 0:
            # 涵蓋值第一個字元的 token
            idx = max(i for i, s in enumerate(starts) if s <= val_at)
            for alt in token_logprobs[idx].top_logprobs or []:
                # 去掉 token 中值之前的部分（例如引號）
                offset = val_at - starts[idx]
                frag = alt.token[offset:] if alt.token[:offset] == token_logprobs[idx].token[:offset] else ""
                frag = frag.strip('"')
                if not frag:
                    continue
                matches = [k for k in opts if k.startswith(frag) or frag.startswith(k)]
                for k in matches:
                    probs[k] += math.exp(alt.logprob) / len(matches)
        total = sum(probs.values())
        if total <= 0:
            probs = {k: (1.0 if k == value else 0.0) for k in opts}
            total, conf_known = 1.0, False
        else:
            conf_known = True
        probs = {k: v / total for k, v in probs.items()}
        result[name] = (probs, conf_known)
    return result


class Predictor:
    def __init__(self, model: str = MODEL, detail: str = DETAIL):
        self.client = OpenAI()
        self.model = model
        self.detail = detail
        self.thresholds = load_thresholds()
        self.calibration = calibration.load()

    def predict_bytes(self, image: bytes) -> dict:
        b64 = base64.b64encode(image).decode()
        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            logprobs=True,
            top_logprobs=10,
            response_format={"type": "json_schema", "json_schema": _schema()},
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": [
                    {"type": "text", "text": "請判讀這張入所照片。"},
                    {"type": "image_url", "image_url": {
                        "url": f"data:{_guess_mime(image)};base64,{b64}", "detail": self.detail}},
                ]},
            ],
        )
        choice = resp.choices[0]
        content = choice.message.content
        parsed = json.loads(content)
        lp = choice.logprobs.content if choice.logprobs else []
        confs = _field_confidences(content, lp, parsed)

        count = parsed["animal_count"]
        kind = parsed["kind"]
        fields, need_confirm = {}, []
        for name, opts in FIELDS.items():
            probs, known = confs[name]
            value = parsed[name]
            raw = round(probs[value], 4)
            conf = calibration.apply(self.calibration, name, kind, value, raw)
            fields[name] = {
                "value": opts[value],
                "code": value,
                "confidence": conf,
                "raw_confidence": raw,
                "top3": [[opts[k], p] for k, p in calibration.alternatives(self.calibration, name, kind, value, probs)],
            }
            th = self.thresholds.get(name, DEFAULT_THRESHOLD)
            if not known or conf < th:
                need_confirm.append(name)
        # 剪耳還沒有標註資料可評估，一律請人確認（交接文件 §4.4）
        if "ear_tip" not in need_confirm:
            need_confirm.append("ear_tip")
        if parsed["kind"] == "dog":
            fields["ear_tip"] = {"value": "不適用", "code": "hidden", "confidence": 1.0, "top3": []}
            need_confirm.remove("ear_tip")

        return {
            "detected": count >= 1,
            "animal_count": count,
            "bbox": None,  # v0 沒有偵測框；v1 換成 YOLO 後補上
            "fields": fields,
            "need_confirm": need_confirm,
            "model_version": f"{MODEL_VERSION} ({self.model})",
            "usage": {"input_tokens": resp.usage.prompt_tokens, "output_tokens": resp.usage.completion_tokens},
        }

    def predict_url(self, url: str, cache_dir: str | None = None) -> dict:
        return self.predict_bytes(fetch_image(url, cache_dir))


if __name__ == "__main__":
    import sys
    p = Predictor()
    src = sys.argv[1]
    if src.startswith("http"):
        out = p.predict_url(src)
    else:
        with open(src, "rb") as f:
            out = p.predict_bytes(f.read())
    print(json.dumps(out, ensure_ascii=False, indent=2))
