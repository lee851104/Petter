@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================================
echo   收容助手｜地端雙模型 AI 判讀服務（RTX 4060 GPU 加速）
echo ========================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [1/2] 首次啟動：建立專屬 Python 環境並安裝 CUDA PyTorch 與模型套件...
    uv venv .venv --python 3.12
    uv pip install --python .venv\Scripts\python.exe torch torchvision --index-url https://download.pytorch.org/whl/cu124
    uv pip install --python .venv\Scripts\python.exe "transformers>=4.49.0" "peft>=0.14.0" "accelerate>=1.2.0" "ultralytics>=8.3.0" "qwen-vl-utils>=0.0.8" fastapi uvicorn python-multipart pillow scipy openai
)

echo [2/2] 啟動 FastAPI 推論伺服器 (http://127.0.0.1:8000) ...
echo 啟動後即可開啟 ../Demo網頁/收容案_demo.html#intake 上傳照片測試！
echo.
.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
pause
