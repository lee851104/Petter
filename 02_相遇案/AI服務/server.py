"""相遇 AI 服務：認養後回報的棄養風險判讀。金鑰只放在這台後端的環境變數，網頁不會看到。

啟動（在 petter 資料夾）：
    python -m uvicorn --app-dir 02_相遇案/AI服務 server:app --port 8001
呼叫：
    curl -X POST http://127.0.0.1:8001/risk -H "Content-Type: application/json" \
         -d '{"text":"最近要搬家，房東好像不能養","behav":"經常"}'

回報內容會送到 OpenAI 判讀；正式上線前要在認養同意書寫明，並只送回報文字，不送認養人姓名電話。
"""
import json
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pydantic import BaseModel, Field

if not os.environ.get("OPENAI_API_KEY") and os.name == "nt":
    # 設了使用者環境變數但終端機還沒重開時，直接從 Windows 登錄讀
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as _k:
            os.environ["OPENAI_API_KEY"] = winreg.QueryValueEx(_k, "OPENAI_API_KEY")[0]
    except OSError:
        pass

MODEL = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
PROMPT_VERSION = "risk-p2"

SYSTEM = """你是台灣動物收容所的「送養後追蹤」助手。認養人定期回報：食慾、精神、亂尿或抓咬的頻率，以及一段自由文字。
請判斷這隻犬貓接下來被棄養或退養的風險，給收容所人員參考：
- 2 高風險：提到搬家後帶不走、房東或家人不准養、經濟上養不起、想送走／退養／棄養、照顧者生病住院，或明確表示撐不下去。
- 1 中風險：照顧壓力大、時間不夠、行為問題（亂尿、抓咬、吠叫）困擾但仍想繼續養。
- 0 低風險：適應良好，或只是一般小狀況。
規則：
- 只根據回報內容判斷，不要臆測沒寫的事。
- 食慾或精神變差是健康問題：health 設 true，但不要做醫療診斷。
- signals 列 1 到 3 個判斷依據，盡量引用回報原文的用字（每個 15 字內），不要加入原文沒有的資訊（例如不要自己猜是貓還是狗）；沒有風險訊號就給空陣列。
- reason 用一句話（30 字內）說明，寫給收容所人員看。"""

SCHEMA = {
    "type": "object",
    "properties": {
        "level": {"type": "integer", "enum": [0, 1, 2]},
        "signals": {"type": "array", "items": {"type": "string"}},
        "reason": {"type": "string"},
        "health": {"type": "boolean"},
    },
    "required": ["level", "signals", "reason", "health"],
    "additionalProperties": False,
}

app = FastAPI(title="相遇 送養後風險判讀", version="0.1")
# Demo 網頁可能用 file:// 開啟，所以允許所有來源；這個服務只開在本機
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["POST", "GET"], allow_headers=["*"])

_client = None


def client():
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


class Report(BaseModel):
    text: str = Field("", max_length=300)
    eat: str = Field("正常", max_length=10)
    mood: str = Field("正常", max_length=10)
    behav: str = Field("沒問題", max_length=10)
    check: str = Field("", max_length=10)


@app.get("/health")
def health():
    return {"ok": True, "model": MODEL, "prompt": PROMPT_VERSION}


@app.post("/risk")
def risk(r: Report):
    user = (f"送養後第 {r.check or '?'} 次回報\n食慾：{r.eat}\n精神：{r.mood}\n亂尿或抓咬：{r.behav}\n"
            f"想說的話：{r.text or '（沒寫）'}")
    try:
        res = client().chat.completions.create(
            model=MODEL,
            temperature=0,
            messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
            response_format={"type": "json_schema", "json_schema": {"name": "risk", "strict": True, "schema": SCHEMA}},
        )
        out = json.loads(res.choices[0].message.content)
    except Exception as e:
        raise HTTPException(502, f"判讀失敗：{type(e).__name__}: {e}")
    return {"lv": out["level"], "sig": out["signals"][:3], "reason": out["reason"], "health": out["health"],
            "model": MODEL, "prompt": PROMPT_VERSION}
