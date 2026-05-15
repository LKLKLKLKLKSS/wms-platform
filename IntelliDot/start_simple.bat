@echo off
chcp 65001 >nul
cd /d "%~dp0backend"

echo ========================================
echo   PulseWMS 簡易啟動（出錯也不會閃退）
echo ========================================
echo.
echo 目前位置: %CD%
echo.

echo --- 步驟 1: 檢查 Python ---
python --version
if errorlevel 1 (
    echo.
    echo [X] Python 沒安裝或不在 PATH
    echo     請到 https://www.python.org 下載安裝
    echo     安裝時要勾「Add Python to PATH」
    echo.
    pause
    exit
)
echo.

echo --- 步驟 2: 安裝套件（已安裝會跳過）---
python -m pip install -r requirements.txt
echo.

echo --- 步驟 3: 看您的電腦 IP ---
ipconfig | findstr "IPv4"
echo.
echo 上面其中一個 192.168.x.x 就是手機要連的 IP
echo 手機網址：http://那個IP:8000/
echo.

echo --- 步驟 4: 啟動伺服器 ---
echo 啟動後請保持此視窗開啟，關閉視窗 = 關閉伺服器
echo 結束請按 Ctrl+C
echo.
python -m uvicorn main:app --host 0.0.0.0 --port 8000

echo.
echo ========================================
echo   伺服器已結束。
echo   若上方有紅色錯誤訊息，請截圖傳給支援。
echo ========================================
pause
