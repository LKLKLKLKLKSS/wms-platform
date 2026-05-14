@echo off
chcp 65001 >nul
echo ========================================================
echo   PulseWMS - 公開 HTTPS 測試通道 (手機掃碼專用)
echo ========================================================
echo.
echo 正在建立安全通道，請稍候...
echo.
echo 【使用說明】
echo 1. 請確認您的後端伺服器 (run_server.bat) 已經啟動並在 8000 port 運行。
echo 2. 稍後下方會出現類似 https://xxxxx.lhr.life 的網址。
echo 3. 請用手機瀏覽器開啟該 HTTPS 網址，即可正常使用相機與掃碼功能！
echo 4. 若要結束通道，請直接關閉此視窗，或按下 Ctrl+C。
echo.
echo ========================================================
ssh -R 80:localhost:8000 nokey@localhost.run -o StrictHostKeyChecking=accept-new
pause
