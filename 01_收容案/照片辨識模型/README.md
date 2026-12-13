# 入所照片判讀系統（雲端基準 v0 ＋ 雙地端 LoRA 模型 v1 比較架構）

本模組提供**三種可動態切換的入所照片 AI 判讀引擎**，使用同一套農業部開放資料**跨收容所切分（Cross-Shelter Split）**與**信心校準（Confidence Calibration → 95% 準確率自動預填門檻）**標準評估，供競賽評審對照與不同硬體條件的收容所選用：

| 代號 (`backend`) | 架構 | 單張速度 | 硬體需求 | 核心優勢與建議適用場域 |
|---|---|---|---|---|
| **`siglip2`**<br>（方案 A：地端輕量高速版） | `YOLO11n` 偵測裁切 ＋<br>`SigLIP2-So400M` LoRA 多任務分類頭 | **極快**<br>GPU `< 30ms`<br>純 CPU `< 300ms` | **無須獨顯**<br>一般行政文書電腦即可 | **公立收容所第一線首選**：完全離線、0 API 費用、照片不出所；支援多隻計數與真實 `bbox` 框選，Temperature Scaling 機率校準最穩。 |
| **`qwenvl`**<br>（方案 B：地端多模態全能版） | `Qwen2.5-VL-3B-Instruct`<br>視覺＋語言雙層 LoRA | 中等<br>GPU / M 系列晶片<br>`~600–1200ms` | 建議 6GB+ VRAM<br>或 Mac M1–M4 (16GB) | **大型收容所／中途協會媒體站**：除結構化建檔外，加上 `?describe=true` 可一鍵生成**毛孩外觀特色一句話描述**供認養小卡使用。 |
| **`openai`**<br>（v0：雲端零部署基準版） | OpenAI `gpt-4.1-mini` ＋<br>`logprobs` 經驗分箱校正 | 約 `2,000ms`<br>（依網路狀況） | 免算力<br>（需連網與金鑰） | **初期免部署快速試點**：不需本地算力即可驗證流程，單張 API 成本低於 `NT$0.05`。 |

---

## 檔案結構

| 檔案 | 用途 |
|---|---|
| `colab_train/Colab_Pro_雙地端模型訓練與比較實驗.ipynb` | **Colab Pro (L4 / A100) 一鍵訓練與三方盲測 Notebook**：自動抓農業部資料、訓練方案 A 與方案 B、執行 Temperature Scaling 校準、產出 `benchmark_comparison.md` 並打包權重 `.zip` |
| `local_predictors.py` | 本機地端推論模組（載入 `models/siglip2_lora_intake` 與 `models/qwen25_vl_lora_intake`，自動偵測 CUDA / Apple MPS / CPU） |
| `predictor.py` | v0 OpenAI 雲端視覺模型推論器 |
| `server.py` | FastAPI 推論服務（支援 `/predict`、`/models`、`/switch_backend` 即時切換三種引擎） |
| `evaluate.py` | 跨收容所真實資料評估工具（支援 `--backend openai \| siglip2 \| qwenvl`） |
| `labels.py` / `prepare_data.py` / `calibration.py` | 欄位對照表、農業部資料下載切分與經驗校正工具 |

---

## Step 1：在本機打包資料集並丟上 Google Colab Pro（L4 或 A100）訓練

> **注意**：農業部（`.gov.tw`）防火牆封鎖海外 IP，Colab 美國機房直連會 `TimeoutError`，因此請先在台灣本機執行打包腳本（約 1～2 分鐘產出單一 ~130MB 輕量壓縮包）。

1. **在台灣本機一鍵下載並壓縮照片**（自動重用 `data/images/` 已快取照片）：
   ```powershell
   uv run --with pillow python colab_train/pack_for_colab.py
   ```
   執行完會產生 `colab_train/colab_dataset_bundle.zip`。
2. 將 `colab_dataset_bundle.zip` 丟進你的 **Google 雲端硬碟根目錄**（`MyDrive/colab_dataset_bundle.zip`，Colab 掛載只要 3 秒且斷線免重傳）。
3. 打開 Google Colab，上傳並開啟 `colab_train/Colab_Pro_雙地端模型訓練與比較實驗.ipynb`。
4. 右上角「變更執行階段類型」選擇 **L4 GPU**（最省點數）或 **A100 GPU**，點擊 **「全部執行 (Run all)」**：
   - 自動掛載 Google Drive 解壓資料集至 Colab 本機 SSD（完全不需連線 `.gov.tw`）。
   - 依序完成 `YOLO11n + SigLIP2-So400M LoRA` 與 `Qwen2.5-VL-3B LoRA` 訓練、驗證集溫度校準與 300 張未見收容所盲測（與 `eval_test.md` 100% 同批測試照片）。
   - 結尾會自動下載並同步備份 `petter_local_models_and_report.zip` 回你的 Google 雲端硬碟。

---

## Step 2：在本機部署雙地端模型與接上 Demo 網頁

1. 將 Colab 下載的 `petter_local_models_and_report.zip` 解壓縮到本資料夾下的 `models/`，結構如下：
   ```text
   01_收容案/照片辨識模型/
   └─ models/
      ├─ benchmark_comparison.md
      ├─ siglip2_lora_intake/      # 方案 A 權重、processor 與 meta.json
      └─ qwen25_vl_lora_intake/    # 方案 B 權重、processor 與 meta.json
   ```
2. 安裝本機推論套件（若僅跑方案 A，純 CPU 版 PyTorch 即可流暢執行）：
   ```powershell
   pip install torch torchvision transformers peft accelerate ultralytics qwen-vl-utils fastapi uvicorn python-multipart pillow scipy
   ```
3. 啟動推論 API（`INTAKE_BACKEND` 預設為 `auto`，偵測到 `models/siglip2_lora_intake` 會自動優先啟用地端高速離線版）：
   ```powershell
   python -m uvicorn server:app --port 8000
   ```
4. 現場展示或測試時**不需重啟伺服器即可切換模型**：
   - 查看目前安裝與啟用狀態：`GET http://127.0.0.1:8000/models`
   - 切換預設引擎（例如切到方案 B）：`curl -X POST "http://127.0.0.1:8000/switch_backend?backend=qwenvl"`
   - 單次指定引擎並生成外觀特色描述：`curl -F "file=@cat.jpg" "http://127.0.0.1:8000/predict?backend=qwenvl&describe=true"`
5. 打開 `../Demo網頁/收容案_demo.html#intake`，按「上傳照片」→「AI 判讀照片」即可直接呼叫地端模型即時填表！

---

## Step 3：（選用）在本機重新跑測試集評估報告

```powershell
# 評估方案 A（輸出 reports/eval_test_siglip2.md）
python evaluate.py --backend siglip2 --split test --n 300

# 評估方案 B（輸出 reports/eval_test_qwenvl.md）
python evaluate.py --backend qwenvl --split test --n 300

# 評估雲端基準 v0（需設定 OPENAI_API_KEY，輸出 reports/eval_test.md）
python evaluate.py --backend openai --split test --n 300
```
