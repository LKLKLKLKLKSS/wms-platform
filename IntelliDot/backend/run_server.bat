@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ========================================================
echo   PulseWMS 後端 + 前端伺服器（區網模式）
echo ========================================================
echo.

REM ---- 1. 找 Python ----
set "PY_CMD="
if exist "venv\Scripts\python.exe" (
    set "PY_CMD=venv\Scripts\python.exe"
    echo [OK] 使用虛擬環境 venv
) else (
    where python >nul 2>&1
    if !errorlevel! == 0 (
        set "PY_CMD=python"
        echo [!] 找不到 venv，使用系統 Python
        echo     建議建立虛擬環境（指令見最下方）
    ) else (
        echo [X] 找不到 Python！請先安裝 Python 3.10+
        echo     下載：https://www.python.org/downloads/
        echo     安裝時務必勾選「Add Python to PATH」
        pause
        exit /b 1
    )
)
echo.

REM ---- 2. 確認 uvicorn / fastapi 已安裝 ----
%PY_CMD% -c "import uvicorn, fastapi, sqlalchemy" >nul 2>&1
if !errorlevel! neq 0 (
    echo [!] 偵測到依賴未安裝，正在安裝 requirements.txt ...
    %PY_CMD% -m pip install -r requirements.txt
    if !errorlevel! neq 0 (
        echo [X] 套件安裝失敗，請手動執行：
        echo     %PY_CMD% -m pip install -r requirements.txt
        pause
        exit /b 1
    )
)

REM ---- 3. 抓區網 IP（拿第一個 IPv4，跳過 127.x） ----
set "LAN_IP="
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /C:"IPv4"') do (
    for /f "tokens=* delims= " %%b in ("%%a") do (
        if not defined LAN_IP 