@echo off
chcp 65001 >nul
echo ========================================
echo   心理疗愈编辑部 - 重启应用
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] 停止旧进程...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *app.py*" 2>nul
timeout /t 2 /nobreak >nul

echo [2/2] 启动应用...
echo.
start http://127.0.0.1:7860
python app.py

pause
