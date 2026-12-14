# 影片製作（Demo 影片自動錄製）

兩支 Demo 影片都是用程式直接操作 Demo 網頁錄出來的，改了 Demo 或腳本後可以重錄，不必手動剪輯。

| 檔案 | 用途 |
|---|---|
| `rec.py` | 共用工具：Playwright 錄螢幕（CDP screencast）、假游標、字幕／右上角標籤、放大特寫、字卡頁，最後用 ffmpeg 輸出 1920×1080 30fps |
| `make_shelter.py` | 收容助手 Demo 影片（對應 `01_收容案/Demo影片/★最新版_收容助手｜Demo影片腳本.md`） |
| `make_meet.py` | 相遇 Demo 影片（對應 `02_相遇案/Demo影片/★最新版_相遇｜Demo影片腳本.md`） |

## 需要的套件

```
pip install playwright==1.58.0 opencv-python-headless imageio-ffmpeg
python -m playwright install chromium
```

## 收容助手

1. 啟動地端照片辨識服務（影片要拍到「本機服務已連線」與真實判讀結果）：
   `01_收容案/照片辨識模型/.venv/Scripts/python -m uvicorn server:app --host 127.0.0.1 --port 8000`（在 `照片辨識模型` 資料夾執行）
2. `python 00_影片製作/make_shelter.py 輸出.mp4`（不給路徑時輸出到 `01_收容案/Demo影片/_render_收容.mp4`）
3. 熱區地圖要連網（國土測繪中心底圖）。

## 相遇

1. 設定 `OPENAI_API_KEY`，啟動送養後判讀服務：
   `python -m uvicorn --app-dir 02_相遇案/AI服務 server:app --port 8001`
2. `python 00_影片製作/make_meet.py 輸出.mp4`

## 換上新版

確認新影片後，依專案規則把舊的 `★最新版_…mp4` 移到該案的 `Demo影片/歷史版本/`（`v編號_月日-時分_說明.mp4`），再把新檔改名成 `★最新版_…mp4`，並更新該資料夾的 README。

`_tmp/` 與 `_render_*.mp4` 是暫存，已列入 `.gitignore`。
