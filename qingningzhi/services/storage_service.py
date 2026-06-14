"""
存储服务封装模块
统一封装 JSON 读写操作
"""

import os
import json


def ensure_dir(filepath):
    """
    确保文件所在目录存在
    
    Args:
        filepath: 文件路径
    """
    dir_path = os.path.dirname(filepath)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)


def read_json(filepath, default=None):
    """
    安全读取 JSON 文件
    
    Args:
        filepath: 文件路径
        default: 默认值（文件不存在或读取失败时返回）
    
    Returns:
        JSON 数据，如果失败则返回 default
    """
    if default is None:
        default = {}
    
    if not os.path.exists(filepath):
        return default
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[JSON读取] 失败 {filepath}: {e}")
        return default


def write_json(filepath, data, ensure_ascii=False, indent=2):
    """
    安全写入 JSON 文件
    
    Args:
        filepath: 文件路径
        data: 要写入的数据
        ensure_ascii: 是否转义非ASCII字符
        indent: 缩进空格数
    """
    try:
        # 确保目录存在
        ensure_dir(filepath)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=ensure_ascii, indent=indent)
    except Exception as e:
        print(f"[JSON写入] 失败 {filepath}: {e}")
