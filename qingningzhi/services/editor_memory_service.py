"""
副主编记忆系统服务模块

功能：
1. 管理副主编的记忆数据（员工列表、今日成果、未完成成果、最近7天日报）
2. 提供 load_memory(), save_memory(), update_memory() 函数
3. 数据保存到 data/editor_memory.json
4. 自动初始化空记忆文件

设计原则：
- 零侵入：不修改任何现有文件和逻辑
- 独立存储：使用独立的 editor_memory.json 文件
- 纯数据管理：不涉及任何 AI 调用
- 服务层下沉：所有逻辑在此模块完成
"""

import os
import json
from datetime import datetime, timedelta


# ==================== 文件路径配置 ====================
def _get_memory_file_path():
    """
    获取 editor_memory.json 文件路径
    
    Returns:
        str: 绝对文件路径
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, "..", "data", "editor_memory.json")


# ==================== 数据结构定义 ====================
def _initialize_empty_memory():
    """
    初始化空记忆结构
    
    Returns:
        dict: 空记忆数据字典
    """
    return {
        "staff_list": [],           # 员工列表
        "today_works": [],          # 今日成果
        "unfinished_works": [],     # 未完成成果
        "recent_reports": []        # 最近7天日报
    }


# ==================== 核心函数 ====================
def load_memory():
    """
    加载副主编记忆数据
    
    如果文件不存在或格式错误，自动初始化空记忆
    
    Returns:
        dict: 记忆数据字典，包含：
            - staff_list: list - 员工列表
            - today_works: list - 今日成果
            - unfinished_works: list - 未完成成果
            - recent_reports: list - 最近7天日报
    """
    memory_file = _get_memory_file_path()
    
    # 检查文件是否存在
    if not os.path.exists(memory_file):
        print(f"[副主编记忆] editor_memory.json 不存在，自动初始化")
        empty_memory = _initialize_empty_memory()
        save_memory(empty_memory)
        return empty_memory
    
    try:
        # 读取文件
        with open(memory_file, 'r', encoding='utf-8') as f:
            memory = json.load(f)
        
        # 验证数据结构
        if not isinstance(memory, dict):
            print(f"[副主编记忆] 数据格式错误，重新初始化")
            empty_memory = _initialize_empty_memory()
            save_memory(empty_memory)
            return empty_memory
        
        # 确保所有必需字段存在
        required_keys = ["staff_list", "today_works", "unfinished_works", "recent_reports"]
        for key in required_keys:
            if key not in memory:
                print(f"[副主编记忆] 缺少字段 '{key}'，自动补充")
                memory[key] = []
        
        return memory
        
    except json.JSONDecodeError as e:
        print(f"[副主编记忆] JSON 解析失败: {e}，重新初始化")
        empty_memory = _initialize_empty_memory()
        save_memory(empty_memory)
        return empty_memory
        
    except Exception as e:
        print(f"[副主编记忆] 加载失败: {e}，使用空记忆")
        return _initialize_empty_memory()


def save_memory(data):
    """
    保存副主编记忆数据到文件
    
    Args:
        data: dict - 要保存的记忆数据字典
    
    Returns:
        bool: 保存是否成功
    """
    memory_file = _get_memory_file_path()
    
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(memory_file), exist_ok=True)
        
        # 写入文件（美化输出）
        with open(memory_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"[副主编记忆] 成功保存记忆数据")
        return True
        
    except Exception as e:
        print(f"[副主编记忆] 保存失败: {e}")
        return False


def update_memory(key, value):
    """
    更新记忆中的特定字段
    
    Args:
        key: str - 要更新的字段名（staff_list / today_works / unfinished_works / recent_reports）
        value: any - 新的值
    
    Returns:
        bool: 更新是否成功
    """
    # 验证字段名
    valid_keys = ["staff_list", "today_works", "unfinished_works", "recent_reports"]
    if key not in valid_keys:
        print(f"[副主编记忆] 无效的字段名: {key}，必须是 {valid_keys} 之一")
        return False
    
    try:
        # 加载当前记忆
        memory = load_memory()
        
        # 更新字段
        memory[key] = value
        
        # 特殊处理：recent_reports 只保留最近7天
        if key == "recent_reports":
            memory[key] = _filter_recent_reports(memory[key])
        
        # 保存更新后的记忆
        success = save_memory(memory)
        
        if success:
            print(f"[副主编记忆] 成功更新字段 '{key}'")
        
        return success
        
    except Exception as e:
        print(f"[副主编记忆] 更新失败: {e}")
        return False


# ==================== 辅助函数 ====================
def _filter_recent_reports(reports):
    """
    过滤最近7天的日报
    
    Args:
        reports: list - 日报列表，每条记录应包含 'date' 字段
    
    Returns:
        list: 过滤后的日报列表（最近7天）
    """
    if not reports:
        return []
    
    # 计算7天前的日期
    seven_days_ago = datetime.now() - timedelta(days=7)
    
    filtered_reports = []
    for report in reports:
        try:
            # 尝试解析日期
            if isinstance(report, dict) and 'date' in report:
                report_date = datetime.fromisoformat(report['date'])
                if report_date >= seven_days_ago:
                    filtered_reports.append(report)
            else:
                # 如果没有日期字段，保留记录
                filtered_reports.append(report)
        except (ValueError, TypeError):
            # 日期解析失败，保留记录
            filtered_reports.append(report)
    
    return filtered_reports


# ==================== 便捷函数 ====================
def add_staff(staff_info):
    """
    添加员工到记忆
    
    Args:
        staff_info: dict - 员工信息
    
    Returns:
        bool: 是否成功
    """
    memory = load_memory()
    memory["staff_list"].append(staff_info)
    return save_memory(memory)


def remove_staff(staff_id):
    """
    从记忆中移除员工
    
    Args:
        staff_id: str - 员工ID
    
    Returns:
        bool: 是否成功
    """
    memory = load_memory()
    memory["staff_list"] = [
        s for s in memory["staff_list"] 
        if s.get("id") != staff_id
    ]
    return save_memory(memory)


def add_today_work(work_info):
    """
    添加今日成果
    
    Args:
        work_info: dict - 成果信息
    
    Returns:
        bool: 是否成功
    """
    memory = load_memory()
    memory["today_works"].append(work_info)
    return save_memory(memory)


def add_unfinished_work(work_info):
    """
    添加未完成成果
    
    Args:
        work_info: dict - 成果信息
    
    Returns:
        bool: 是否成功
    """
    memory = load_memory()
    memory["unfinished_works"].append(work_info)
    return save_memory(memory)


def add_daily_report(report_info):
    """
    添加日报（自动过滤超过7天的旧报告）
    
    Args:
        report_info: dict - 日报信息，应包含 'date' 字段
    
    Returns:
        bool: 是否成功
    """
    memory = load_memory()
    memory["recent_reports"].append(report_info)
    memory["recent_reports"] = _filter_recent_reports(memory["recent_reports"])
    return save_memory(memory)


def get_memory_summary():
    """
    获取记忆摘要
    
    Returns:
        dict: 包含各项数量的摘要
    """
    memory = load_memory()
    return {
        "staff_count": len(memory.get("staff_list", [])),
        "today_works_count": len(memory.get("today_works", [])),
        "unfinished_works_count": len(memory.get("unfinished_works", [])),
        "recent_reports_count": len(memory.get("recent_reports", []))
    }
