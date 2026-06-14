@echo off
chcp 65001 >nul
echo ========================================
echo   心理疗愈编辑部 - 启动脚本
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] 检查Ollama服务...
ollama list >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Ollama未安装或未运行
    echo 请先运行: ollama serve
    pause
    exit /b 1
)
echo ✅ Ollama正常运行

echo.
echo [2/3] 检查依赖...
python -c "import gradio, requests" 2>nul
if %errorlevel% neq 0 (
    echo ⚠️  安装依赖...
    pip install -r requirements.txt
)
echo ✅ 依赖检查完成

echo.
echo [3/3] 启动应用...
echo.
echo 🌐 应用将在浏览器中自动打开
echo 📍 地址: http://127.0.0.1:7860
echo.
echo 按 Ctrl+C 停止服务器
echo ========================================
echo.

python app.py

pause
