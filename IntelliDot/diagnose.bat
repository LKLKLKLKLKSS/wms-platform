@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0backend"

echo ============================================================
echo   PulseWMS 啟動診斷工具
echo ============================================================
echo.

echo [檢查 1/5] Python 是否已安裝？
where python >nul 2>&1
if !errorlevel! == 0 (
    for /f "delims=" %%v in ('python --version 2^>^&1') do echo    OK: %%v
) else (
    echo    [失敗] 找不到 Python！
    echo    解決方法：到 https://www.python.org/downloads/ 下載安裝
    echo              安裝時務必勾選「Add Python to PATH」
    goto :end
)
echo.

echo [檢查 2/5] 虛擬環境 venv 是否存在？
if exist "venv\Scripts\python.exe" (
    echo    OK: 找到 backend\venv
    set "PY_CMD=venv\Scripts\python.exe"
) else (
    echo    [警告] 沒有 venv，將使用系統 Python
    set "PY_CMD=python"
)
echo.

echo [檢查 3/5] 套件 fastapi / uvicorn / sqlalchemy 是否已裝？
!PY_CMD! -c "import fastapi, uvicorn, sqlalchemy" 2>nul
if !errorlevel! == 0 (
    echo    OK: 套件齊全
) else (
    echo    [失敗] 套件未安裝，現在試著裝...
    !PY_CMD! -m pip install -r requirements.txt
    if !errorlevel! neq 0 (
        echo    [失敗] 安裝失敗，請手動執行：
        echo      !PY_CMD! -m pip install -r requirements.txt
        goto :end
    )
)
echo.

echo [檢查 4/5] 8000 port 是否已被佔用？
netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul
if !errorlevel! == 0 (
    echo    [失敗] 8000 port 已被佔用！
    echo    請看是誰佔用：
    netstat -ano | findstr ":8000 " | findstr "LISTENING"
    echo    解決：先用工作管理員結束該程式，或改用其他 port
    goto :end
) else (
    echo    OK: 8000 port 沒被佔用
)
echo.

echo [檢查 5/5] 試著啟動 uvicorn（5 秒後自動停止測試）...
echo.
start /b cmd /c "!PY_CMD! -m uvicorn main:app --host 127.0.0.1 --port 8000 > server_test.log 2>&1"
timeout /t 5 /nobreak >nul
echo === 測試紀錄 ===
type server_test.log 2>nul
echo.
echo === 結束測試 ===
taskkill /f /im python.exe >nul 2>&1
del server_test.log >nul 2>&1
echo.

echo ============================================================
echo   診斷完成！
echo ============================================================
echo.
echo 如果上面 5 步都 OK，請直接執行 backend\run_server.bat
echo 如果還是不行，把這個視窗整個截圖傳給我看。
echo.

:end
pause
