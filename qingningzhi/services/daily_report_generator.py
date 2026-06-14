"""
日报生成服务模块

功能：
1. 从员工和成果数据生成今日日报
2. 调用 Ollama AI 生成符合格式的日报内容
3. 保存日报到 data/reports/YYYY-MM-DD.md

设计原则：
- 零侵入：不修改任何现有文件和逻辑
- 独立服务：复用 ollama_service，不修改其代码
- 纯函数实现：易于测试和维护
"""

import os
import json
from datetime import datetime
from services.ollama_service import call_ollama


# ==================== 文件路径配置 ====================
def _get_reports_dir():
    """获取日报目录路径"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    reports_dir = os.path.join(current_dir, "..", "data", "reports")
    os.makedirs(reports_dir, exist_ok=True)
    return reports_dir


def _get_today_report_path():
    """获取今日日报文件路径"""
    reports_dir = _get_reports_dir()
    today = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(reports_dir, f"{today}.md")


# ==================== 数据加载 ====================
def _load_staff_list():
    """
    从 staff.json 加载已招募员工列表
    
    Returns:
        list: 员工信息列表
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    staff_file = os.path.join(current_dir, "..", "data", "staff.json")
    
    if not os.path.exists(staff_file):
        return []
    
    try:
        with open(staff_file, 'r', encoding='utf-8') as f:
            staff_list = json.load(f)
        
        if not isinstance(staff_list, list):
            return []
        
        # 格式化员工信息
        formatted_staff = []
        for staff in staff_list:
            formatted_staff.append({
                "name": staff.get("name", "未知"),
                "role": staff.get("role", "未分配"),
                "recruit_time": staff.get("recruit_time", "")
            })
        
        return formatted_staff
        
    except Exception as e:
        print(f"[日报生成] 加载员工列表失败: {e}")
        return []


def _load_today_works():
    """
    从 works.json 加载今日成果
    
    Returns:
        list: 今日成果列表
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    works_file = os.path.join(current_dir, "..", "data", "works.json")
    
    if not os.path.exists(works_file):
        return []
    
    try:
        with open(works_file, 'r', encoding='utf-8') as f:
            works_list = json.load(f)
        
        if not isinstance(works_list, list):
            return []
        
        # 筛选今天的成果
        today = datetime.now().strftime("%Y-%m-%d")
        today_works = []
        
        for work in works_list:
            timestamp = work.get("timestamp", "")
            if timestamp.startswith(today):
                today_works.append({
                    "author": work.get("char_name", "未知"),
                    "role": work.get("role", "未分配"),
                    "content_preview": work.get("content", "")[:100] + "..." if len(work.get("content", "")) > 100 else work.get("content", "")
                })
        
        return today_works
        
    except Exception as e:
        print(f"[日报生成] 加载今日成果失败: {e}")
        return []


# ==================== Prompt 构建 ====================
def _build_prompt(staff_list, works_list):
    """
    构建日报生成 Prompt
    
    Args:
        staff_list: list - 员工列表
        works_list: list - 今日成果列表
    
    Returns:
        str: 完整的 Prompt
    """
    # 格式化员工列表
    staff_info = ""
    if staff_list:
        for i, staff in enumerate(staff_list, 1):
            staff_info += f"{i}. {staff['name']} - {staff['role']}\n"
    else:
        staff_info = "暂无已招募员工\n"
    
    # 格式化成果列表
    works_info = ""
    if works_list:
        for i, work in enumerate(works_list, 1):
            works_info += f"{i}. {work['author']} ({work['role']}): {work['content_preview']}\n"
    else:
        works_info = "今日暂无成果\n"
    
    # 构建完整 Prompt
    prompt = f"""你是《心灵之旅》副主编，语气正式温和专业。

编辑部成员：
{staff_info}

今日成果：
{works_info}

请根据以上信息生成一份编辑部今日日报，格式如下：

# 编辑部今日日报

## 工作概况
[简要总结今日整体工作情况]

## 员工状态点评
[对每位员工的工作状态进行点评]

## 待完成事项
[列出需要继续跟进的事项]

## 副主编建议
[给出专业的管理建议]

## 今日寄语
[一句温暖的心灵寄语]

要求：
1. 语气正式、温和、专业
2. 内容积极向上，体现人文关怀
3. 每部分简洁明了，避免冗长
4. 总字数控制在800字以内
"""
    
    return prompt


# ==================== 日报生成 ====================
def generate_daily_report():
    """
    生成今日日报
    
    Returns:
        tuple: (success: bool, report_content: str, file_path: str)
    """
    try:
        print("[日报生成] 开始生成今日日报...")
        
        # 1. 加载数据
        staff_list = _load_staff_list()
        works_list = _load_today_works()
        
        print(f"[日报生成] 加载到 {len(staff_list)} 名员工，{len(works_list)} 条今日成果")
        
        # 2. 检查数据
        if not staff_list and not works_list:
            return False, "⚠️ 暂无员工和成果数据，无法生成日报", ""
        
        # 3. 构建 Prompt
        prompt = _build_prompt(staff_list, works_list)
        
        # 4. 调用 Ollama 生成日报
        print("[日报生成] 调用 Ollama AI 生成日报...")
        system_prompt = "你是《心灵之旅》副主编，负责撰写编辑部日报。"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        report_content = call_ollama(model="qwen2.5:3b", messages=messages)
        
        if not report_content or "错误" in report_content or "出错" in report_content:
            return False, f"❌ AI 生成失败: {report_content}", ""
        
        print(f"[日报生成] AI 生成成功，内容长度: {len(report_content)} 字符")
        
        # 5. 保存日报
        file_path = _save_report(report_content)
        
        if file_path:
            print(f"[日报生成] 日报已保存到: {file_path}")
            return True, report_content, file_path
        else:
            return False, report_content + "\n\n⚠️ 保存文件失败", ""
        
    except Exception as e:
        error_msg = f"❌ 日报生成失败: {str(e)}"
        print(f"[日报生成] {error_msg}")
        import traceback
        traceback.print_exc()
        return False, error_msg, ""


# ==================== 文件保存 ====================
def _save_report(content):
    """
    保存日报到文件
    
    Args:
        content: str - 日报内容
    
    Returns:
        str: 文件路径，失败返回空字符串
    """
    try:
        file_path = _get_today_report_path()
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"[日报生成] 成功保存日报到: {file_path}")
        return file_path
        
    except Exception as e:
        print(f"[日报生成] 保存失败: {e}")
        return ""


# ==================== 便捷函数 ====================
def get_today_report_path():
    """获取今日日报文件路径（公开接口）"""
    return _get_today_report_path()


def has_today_report():
    """检查今日是否已生成日报"""
    file_path = _get_today_report_path()
    return os.path.exists(file_path)
