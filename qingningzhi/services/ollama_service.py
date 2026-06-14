"""
Ollama API 服务封装模块
统一封装 Ollama 调用逻辑
"""

import requests


def call_ollama(model, messages, timeout=60):
    """
    调用 Ollama API
    
    Args:
        model: 模型名称（如 "qwen2.5:3b"）
        messages: 消息列表，包含 system/user/assistant 角色
        timeout: 超时时间（秒），默认60秒
    
    Returns:
        AI 回复内容字符串，如果失败则返回错误提示
    """
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": model,
                "messages": messages,
                "stream": False
            },
            timeout=timeout
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get('message', {}).get('content', '').strip()
        else:
            return "抱歉，我现在无法回应。请稍后再试。"
            
    except Exception as e:
        print(f"[Ollama调用] 错误: {e}")
        return "（系统提示：生成回复时出错）"
