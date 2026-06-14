"""
副主编审核服务模块

功能：
1. 调用 Ollama AI 生成作品审核结果
2. 解析审核结论和视觉规范
3. 更新 workflow_meta.json 中的状态和工作流记录

设计原则：
- 零侵入：不修改任何现有文件和逻辑
- 独立服务：复用 ollama_service，不修改其代码
- 纯函数实现：易于测试和维护
"""

import os
import json
from datetime import datetime
from services.ollama_service import call_ollama


# ==================== Prompt 构建 ====================
def _build_review_prompt(title, author, content):
    """
    构建审核 Prompt
    
    Args:
        title: str - 作品标题
        author: str - 作者
        content: str - 作品正文
    
    Returns:
        str: 完整的 Prompt
    """
    prompt = f"""你是《清宁志》副主编兼美术总监。
请审核以下作品：
标题：{title}
作者：{author}
正文：{content}

仅输出以下内容，不要多余文字：
审核结论：通过/不通过
视觉风格：国风治愈/梵高印象派/水墨写意
统一色调：暖黄色/冷蓝色/莫兰迪色
构图要求：留白充足/主体居中/满版构图
"""
    
    return prompt


# ==================== AI 审核生成 ====================
def generate_review(title, author, content):
    """
    调用 Ollama AI 生成审核结果
    
    Args:
        title: str - 作品标题
        author: str - 作者
        content: str - 作品正文
    
    Returns:
        dict: 审核结果，包含：
            - conclusion: str - 审核结论（通过/不通过）
            - style: str - 视觉风格
            - color: str - 统一色调
            - composition: str - 构图要求
            - raw_output: str - AI原始输出
    """
    try:
        print(f"[副主编审核] 开始审核作品: {title}")
        
        # 构建 Prompt
        prompt = _build_review_prompt(title, author, content)
        
        # 调用 Ollama
        system_prompt = "你是《清宁志》副主编兼美术总监，负责审核作品并制定视觉规范。"
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        raw_output = call_ollama(model="qwen2.5:3b", messages=messages)
        
        if not raw_output or "错误" in raw_output or "出错" in raw_output:
            print(f"[副主编审核] AI 生成失败: {raw_output}")
            return None
        
        print(f"[副主编审核] AI 生成成功")
        
        # 解析审核结果
        review_result = _parse_review_output(raw_output)
        review_result["raw_output"] = raw_output
        
        return review_result
        
    except Exception as e:
        print(f"[副主编审核] 生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None


# ==================== 结果解析 ====================
def _parse_review_output(raw_output):
    """
    解析 AI 输出的审核结果
    
    Args:
        raw_output: str - AI 原始输出
    
    Returns:
        dict: 结构化的审核结果
    """
    result = {
        "conclusion": "不通过",  # 默认值
        "style": "国风治愈",      # 默认值
        "color": "暖黄色",        # 默认值
        "composition": "留白充足"  # 默认值
    }
    
    try:
        lines = raw_output.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            
            if '审核结论' in line or '结论' in line:
                if '通过' in line and '不通过' not in line:
                    result["conclusion"] = "通过"
                else:
                    result["conclusion"] = "不通过"
            
            elif '视觉风格' in line or '风格' in line:
                if '国风治愈' in line:
                    result["style"] = "国风治愈"
                elif '梵高印象派' in line:
                    result["style"] = "梵高印象派"
                elif '水墨写意' in line:
                    result["style"] = "水墨写意"
            
            elif '统一色调' in line or '色调' in line:
                if '暖黄色' in line:
                    result["color"] = "暖黄色"
                elif '冷蓝色' in line:
                    result["color"] = "冷蓝色"
                elif '莫兰迪色' in line:
                    result["color"] = "莫兰迪色"
            
            elif '构图要求' in line or '构图' in line:
                if '留白充足' in line:
                    result["composition"] = "留白充足"
                elif '主体居中' in line:
                    result["composition"] = "主体居中"
                elif '满版构图' in line:
                    result["composition"] = "满版构图"
        
        print(f"[副主编审核] 解析结果: {result}")
        return result
        
    except Exception as e:
        print(f"[副主编审核] 解析失败: {e}")
        return result


# ==================== 工作流元数据管理 ====================
def _get_workflow_meta_path():
    """获取 workflow_meta.json 文件路径"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, "..", "data", "workflow_meta.json")


def _load_workflow_meta():
    """加载 workflow_meta.json"""
    meta_file = _get_workflow_meta_path()
    
    if not os.path.exists(meta_file):
        return {"works": {}}
    
    try:
        with open(meta_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[副主编审核] 加载 workflow_meta.json 失败: {e}")
        return {"works": {}}


def _save_workflow_meta(meta):
    """保存 workflow_meta.json"""
    meta_file = _get_workflow_meta_path()
    
    try:
        os.makedirs(os.path.dirname(meta_file), exist_ok=True)
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"[副主编审核] 保存 workflow_meta.json 失败: {e}")
        return False


# ==================== 审核操作 ====================
def approve_work(work_id, visual_standard):
    """
    审核通过处理
    
    Args:
        work_id: str - 作品ID
        visual_standard: dict - 视觉规范
    
    Returns:
        bool: 是否成功
    """
    try:
        print(f"[副主编审核] 审核通过作品: {work_id}")
        
        # 加载元数据
        meta = _load_workflow_meta()
        
        # 确保 works 节点存在
        if "works" not in meta:
            meta["works"] = {}
        
        # 确保该作品节点存在
        if work_id not in meta["works"]:
            meta["works"][work_id] = {
                "status": "review",
                "workflow_history": []
            }
        
        # 更新状态为 illustration
        meta["works"][work_id]["status"] = "illustration"
        
        # 保存视觉规范
        meta["works"][work_id]["visual_standard"] = visual_standard
        
        # === 新增：同步更新 works.json ===
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        works_file = os.path.join(current_dir, "..", "data", "works.json")
        
        if os.path.exists(works_file):
            with open(works_file, 'r', encoding='utf-8') as f:
                works = json.load(f)
            
            for work in works:
                work_id_from_work = f"{work['char_id']}_{work['timestamp'].replace(' ', '_').replace(':', '-')}"
                if work_id_from_work == work_id:
                    work['status'] = 'illustration'
                    break
            
            with open(works_file, 'w', encoding='utf-8') as f:
                json.dump(works, f, ensure_ascii=False, indent=2)
        # === works.json 同步更新结束 ===

        # 添加工作流记录
        now = datetime.now().isoformat()
        workflow_record = {
            "role": "editor",
            "action": "审核通过+生成视觉规范",
            "time": now,
            "comment": f"视觉风格: {visual_standard.get('style', '')}, 色调: {visual_standard.get('color', '')}, 构图: {visual_standard.get('composition', '')}"
        }
        meta["works"][work_id]["workflow_history"].append(workflow_record)

        # 保存
        success = _save_workflow_meta(meta)
        
        if success:
            print(f"[副主编审核] 审核通过成功，状态已更新为 illustration")
        
        return success
        
    except Exception as e:
        print(f"[副主编审核] 审核通过失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def reject_work(work_id):
    """
    退回修改处理
    
    Args:
        work_id: str - 作品ID
    
    Returns:
        bool: 是否成功
    """
    try:
        print(f"[副主编审核] 退回修改作品: {work_id}")
        
        # 加载元数据
        meta = _load_workflow_meta()
        
        # 确保 works 节点存在
        if "works" not in meta:
            meta["works"] = {}
        
        # 确保该作品节点存在
        if work_id not in meta["works"]:
            meta["works"][work_id] = {
                "status": "review",
                "workflow_history": []
            }
        
        # 更新状态为 draft
        meta["works"][work_id]["status"] = "draft"
        
        # === 新增：同步更新 works.json ===
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        works_file = os.path.join(current_dir, "..", "data", "works.json")
        
        if os.path.exists(works_file):
            with open(works_file, 'r', encoding='utf-8') as f:
                works = json.load(f)
            
            for work in works:
                work_id_from_work = f"{work['char_id']}_{work['timestamp'].replace(' ', '_').replace(':', '-')}"
                if work_id_from_work == work_id:
                    work['status'] = 'draft'
                    break
            
            with open(works_file, 'w', encoding='utf-8') as f:
                json.dump(works, f, ensure_ascii=False, indent=2)
        # === works.json 同步更新结束 ===

        # 添加工作流记录
        now = datetime.now().isoformat()
        workflow_record = {
            "role": "editor",
            "action": "退回修改",
            "time": now,
            "comment": "需要进一步完善"
        }
        meta["works"][work_id]["workflow_history"].append(workflow_record)

        # 保存
        success = _save_workflow_meta(meta)
        
        if success:
            print(f"[副主编审核] 退回修改成功，状态已更新为 draft")
        
        return success
        
    except Exception as e:
        print(f"[副主编审核] 退回修改失败: {e}")
        import traceback
        traceback.print_exc()
        return False


# ==================== 便捷函数 ====================
def get_visual_standard(work_id):
    """
    获取作品的视觉规范
    
    Args:
        work_id: str - 作品ID
    
    Returns:
        dict: 视觉规范，不存在返回 None
    """
    meta = _load_workflow_meta()
    
    if work_id in meta.get("works", {}):
        return meta["works"][work_id].get("visual_standard")
    
    return None


# ==================== 便捷函数：提交审核和删除 ====================
def submit_for_review(work_id):
    """
    提交审核（draft → review），并自动生成AI审核结果
    
    Args:
        work_id: 成果ID
    
    Returns:
        bool: 是否成功
    """
    try:
        # 导入工作流管理模块
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
        from ui.workflow_history_manager import change_work_status
        
        print(f"[副主编审核] 提交审核: {work_id}")
        
        # 调用通用状态变更函数
        success = change_work_status(
            work_id=work_id,
            new_status="review",
            role="author",
            action="提交审核",
            comment="作者主动提交审核"
        )
        
        if success:
            print(f"[副主编审核] 提交成功，状态已更新为 review")
            
            # 自动生成AI审核结果
            try:
                # 加载成果数据
                works_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'works.json')
                if os.path.exists(works_file):
                    with open(works_file, 'r', encoding='utf-8') as f:
                        works = json.load(f)
                    
                    # 查找对应成果
                    # work_id 格式: "{char_id}_{YYYY-MM-DD_HH-MM-SS}"
                    
                    # 正确提取时间戳部分
                    if '_' in work_id:
                        first_underscore = work_id.index('_')
                        work_timestamp_encoded = work_id[first_underscore + 1:]
                        
                        # 将编码格式转换回原始格式
                        date_part, time_part = work_timestamp_encoded.split('_', 1)
                        time_part_converted = time_part.replace('-', ':')
                        work_timestamp = f"{date_part} {time_part_converted}"
                    else:
                        work_timestamp = work_id
                    
                    selected_work = None
                    for work in works:
                        work_ts = work.get('timestamp', '')
                        # 精确匹配时间戳
                        if work_ts == work_timestamp:
                            selected_work = work
                            print(f"[副主编审核] DEBUG: 找到匹配的成果 work_ts={work_ts}")
                            break
                    
                    if not selected_work:
                        print(f"[副主编审核] 警告：未找到成果数据")
                        print(f"[副主编审核] DEBUG: 期望的时间戳='{work_timestamp}'")

                    if selected_work:
                        title = selected_work.get('char_name', '未知')
                        author = selected_work.get('role', '未分配')
                        content = selected_work.get('content', '')
                        
                        print(f"[副主编审核] 开始生成AI审核结果...")
                        
                        # 调用AI生成审核结果
                        review_result = generate_review(title, author, content)
                        
                        # 保存审核结果到 workflow_meta.json
                        meta = _load_workflow_meta()
                        if work_id in meta.get("works", {}):
                            meta["works"][work_id]["review_result"] = review_result
                            meta["works"][work_id]["review_time"] = datetime.now().isoformat()
                            _save_workflow_meta(meta)
                            print(f"[副主编审核] AI审核结果已保存")
                        else:
                            print(f"[副主编审核] 警告：未在元数据中找到 {work_id}")
                    else:
                        print(f"[副主编审核] 警告：未找到成果数据")
            except Exception as e:
                print(f"[副主编审核] 警告：生成AI审核结果失败: {e}")
                # 不阻断主流程，继续返回成功
        
        return success
        
    except Exception as e:
        print(f"[副主编审核] 提交失败: {e}")
        return False


def delete_work(work_id):
    """
    删除成果（仅从workflow_meta.json删除，不修改works.json）
    
    Args:
        work_id: 成果ID
    
    Returns:
        bool: 是否成功
    """
    try:
        # 导入工作流管理模块
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
        from ui.workflow_history_manager import delete_work_from_meta
        
        print(f"[副主编审核] 删除成果: {work_id}")
        
        # 调用通用删除函数
        success = delete_work_from_meta(work_id)
        
        if success:
            print(f"[副主编审核] 删除成功")
        
        return success
        
    except Exception as e:
        print(f"[副主编审核] 删除失败: {e}")
        return False
