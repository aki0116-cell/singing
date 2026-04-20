@echo off
TITLE Music Data Sync Pipeline

:: 1. 設定專案路徑
cd /d "C:\Users\kniou\Documents\project_in_1141\ktv_web\bakend\row_db"

:: 2. 設定 PYTHONPATH (確保能抓到 dot 資料夾)
set PYTHONPATH=%CD%

:: 3. 啟動 Conda 環境
call conda activate env_backend_web_ktv

:: 4. 執行程式 (修正：去掉 .py)
echo Starting Music Data Sync Pipeline...
python -m dot.src.raw_data_pipeline

:: 5. 結束後暫停
pause