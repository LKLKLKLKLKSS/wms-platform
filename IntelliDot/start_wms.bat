@echo off
chcp 65001 >nul
cd /d "%~dp0backend"

echo PulseWMS 啟動中，請稍候...
echo.

python launcher.py
if errorlevel 1 (
    echo.
    echo [X] Python 沒裝或執行失敗
    echo     請到 https://www