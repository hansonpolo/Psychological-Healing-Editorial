"""
工作流状态管理工具模块
用于管理工作流履历和成果状态（独立于原有数据文件）
"""

import os
import json
from datetime import datetime


# 工作流元数据文件路径
WORKFLOW_META_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "workflow_meta.json")


def load_workflow_meta():
    """
    加载工作流元数据
    
    Returns:
        工作流元数据字典，如果文件不存在则返回默认结构
    """
    if not os.path.exists(WORKFLOW_META_FILE):
        return {
            "work_sessions": [],
            "status_history": [],
            "last_updated": ""
        }
    
    try:
        with open(WORKFLOW_META_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[工作流元数据] 读取失败: {e}")
        return {
            "work_sessions": [],
            "status_history": [],
            "last_updated": ""
        }


def save_workflow_meta(meta_data):
    """
    保存工作流元数据
    
    Args:
        meta_data: 工作流元数据字典
    """
    try:
        # 确保 data 目录存在
        data_dir = os.path.dirname(WORKFLOW_META_FILE)
        if not os.path.exists(data_dir):
            os.makedirs(data_dir, exist_ok=True)
        
        # 更新时间戳
        meta_data['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        with open(WORKFLOW_META_FILE, 'w', encoding='utf-8') as f:
            json.dump(meta_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[工作流元数据] 保存失败: {e}")


def update_work_status(char_id, char_name, role, action, timestamp=None):
    """
    更新工作流状态记录
    
    Args:
        char_id: 角色ID
        char_name: 角色姓名
        role: 岗位
        action: 操作类型（如"招募"、"辞退"、"生成成果"等）
        timestamp: 时间戳（可选，默认为当前时间）
    """
    if timestamp is None:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    meta = load_workflow_meta()
    
    # 添加状态历史记录
    status_record = {
        "char_id": char_id,
        "char_name": char_name,
        "role": role,
        "action": action,
        "timestamp": timestamp
    }
    meta['status_history'].append(status_record)
    
    # 保留最近100条记录
    if len(meta['status_history']) > 100:
        meta['status_history'] = meta['status_history'][-100:]
    
    save_workflow_meta(meta)


def record_work_session(char_id, char_name, role, work_type, content_summary, timestamp=None):
    """
    记录工作会话
    
    Args:
        char_id: 角色ID
        char_name: 角色姓名
        role: 岗位
        work_type: 工作类型
        content_summary: 内容摘要
        timestamp: 时间戳（可选，默认为当前时间）
    """
    if timestamp is None:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    meta = load_workflow_meta()
    
    # 添加工作会话记录
    session_record = {
        "char_id": char_id,
        "char_name": char_name,
        "role": role,
        "work_type": work_type,
        "content_summary": content_summary[:100] + "..." if len(content_summary) > 100 else content_summary,
        "timestamp": timestamp
    }
    meta['work_sessions'].append(session_record)
    
    # 保留最近50条记录
    if len(meta['work_sessions']) > 50:
        meta['work_sessions'] = meta['work_sessions'][-50:]
    
    save_workflow_meta(meta)
