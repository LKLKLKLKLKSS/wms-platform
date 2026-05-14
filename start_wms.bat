@echo off
echo ========================================
echo   啟動 WMS 系統 (包含前端介面與後端 API)
echo ========================================
cd /d "%~dp0backend"
call run_server.bat
