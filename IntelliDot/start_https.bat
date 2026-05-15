@echo off
chcp 65001 >nul
cd /d "%~dp0backend"

echo PulseWMS HTTPS 模式啟動中（手機相機專用）...
echo.

python launcher_https.py
if errorlevel 1 (
    echo.
    echo [X] Python 沒裝或執行失敗
    echo     請到 https://www.python.org/downloads/ 下載 Python 3.10+
    echo     安裝時務必勾選 Add Python to PATH
)

echo.
pause
