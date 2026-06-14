# 心理疗愈编辑部 - PowerShell启动脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  心理疗愈编辑部 - 启动脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 切换到脚本所在目录
Set-Location $PSScriptRoot

# [1/3] 检查Ollama服务
Write-Host "[1/3] 检查Ollama服务..." -ForegroundColor Yellow
try {
    $ollamaCheck = ollama list 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Ollama正常运行" -ForegroundColor Green
    } else {
        Write-Host "❌ Ollama未运行" -ForegroundColor Red
        Write-Host "请先运行: ollama serve" -ForegroundColor Yellow
        Read-Host "按回车键退出"
        exit 1
    }
} catch {
    Write-Host "❌ Ollama未安装" -ForegroundColor Red
    Write-Host "请先安装Ollama: https://ollama.com" -ForegroundColor Yellow
    Read-Host "按回车键退出"
    exit 1
}

Write-Host ""

# [2/3] 检查依赖
Write-Host "[2/3] 检查依赖..." -ForegroundColor Yellow
try {
    python -c "import gradio, requests" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ 依赖检查完成" -ForegroundColor Green
    } else {
        Write-Host "⚠️  安装依赖..." -ForegroundColor Yellow
        pip install -r requirements.txt
    }
} catch {
    Write-Host "❌ Python环境错误" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}

Write-Host ""

# [3/3] 启动应用
Write-Host "[3/3] 启动应用..." -ForegroundColor Yellow
Write-Host ""
Write-Host "🌐 应用将在浏览器中自动打开" -ForegroundColor Cyan
Write-Host "📍 地址: http://127.0.0.1:7860" -ForegroundColor Cyan
Write-Host ""
Write-Host "按 Ctrl+C 停止服务器" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 启动应用
python app.py
