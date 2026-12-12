# 入所照片判讀 v0（OpenAI 視覺模型）

依 `交接.md` 的 v0 路線：不訓練，直接用 OpenAI 視覺模型判讀，再用農業部真實資料評估、決定信心門檻。

## 檔案

| 檔案 | 用途 |
|---|---|
| `labels.py` | 欄位選項、農業部標籤對照表（花色對照在這裡改） |
| `prepare_data.py` | 下載農業部開放資料 → `data/dataset.csv`，依收容所切 train/val/test |
| `predictor.py` | 呼叫 OpenAI，回傳交接文件 §3.2 格式；信心分數由 logprobs 計算 |
| `evaluate.py` | 用真實資料評估：準確率、Macro-F1、ECE、自動預填率 @95%；可寫入 `thresholds.json` |
| `server.py` | FastAPI：`POST /predict`（上傳照片） |

## 使用步驟

1. 設定金鑰（只放在本機環境變數，**不要**寫進網頁或程式檔）：

   ```powershell
   [Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "你的金鑰", "User")
   ```

   設定後要重開終端機才會生效。

2. 更新資料：`python prepare_data.py`（`data/` 不在 git 倉庫裡，第一次要先跑這步下載）
3. 試一張：`python predictor.py https://www.pet.gov.tw/upload/pic/xxxx.png`
4. 用訓練集建立信心校正表：`python evaluate.py --split train --n 200 --fit-calibration` → `calibration.json`
   （GPT 的原始機率幾乎都是 99% 以上，答錯也一樣；校正後的信心＝「模型這樣判時實際答對的比例」，見 `calibration.py`）
5. 在驗證集決定門檻：`python evaluate.py --split val --n 150 --write-thresholds`
6. 在測試集評估：`python evaluate.py --split test --n 300` → `reports/eval_test.md`
7. 開 API：`python -m uvicorn server:app --port 8000`

8. 接 Demo 網頁：保持第 7 步的 API 開著，打開 `../Demo網頁/收容案_demo.html#intake`，按「上傳照片」→「AI 判讀照片」。
   - 上傳的照片會送到 `http://127.0.0.1:8000/predict`；API 沒開時會提示並退回模擬結果
   - 三個「示範」按鈕仍是模擬結果（離線也能錄影）
   - 信心低的欄位顯示「請確認」，旁邊列出前幾名選項，點一下就會填入
   - 修改前的網頁備份在 `../Demo網頁/歷史版本/收容案_demo_接模型前備份.html`

換模型：設定 `OPENAI_MODEL`。必須是支援 logprobs 的非推理模型，否則沒有信心分數，所有欄位都會變成「請確認」。

## 限制

- 年紀只分幼年／成年（農業部資料只有這兩類）
- 剪耳沒有真實標籤，一律請人確認
- 沒有偵測框（`bbox` 為 null），多隻動物時只描述最清楚的一隻，`animal_count` 會告知數量
- 照片會傳送到 OpenAI，請先確認照片授權（交接文件 §4.6）
