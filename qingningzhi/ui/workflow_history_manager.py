"""
工作流历史管理模块 - 独立管理工作流元数据

功能：
1. 加载/保存 workflow_meta.json
2. 自动初始化 workflow_history（首次访问时）
3. 提供获取工作履历的接口
4. 渲染美观的时间轴HTML

设计原则：
- 零侵入：不修改 works.json 文件结构
- 独立存储：使用 workflow_meta.json 单独管理
- 向后兼容：旧数据自动初始化
- UI层处理：所有逻辑在此模块完成
"""

import os
import json
from datetime import datetime


# ==================== 文件路径配置 ====================
def get_workflow_meta_path():
    """获取 workflow_meta.json 文件路径"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, "..", "data", "workflow_meta.json")


# ==================== 数据加载与保存 ====================
def load_workflow_meta():
    """
    加载工作流元数据
    
    Returns:
        dict: 工作流元数据字典，格式：{"works": {...}}
    """
    meta_file = get_workflow_meta_path()
    
    if not os.path.exists(meta_file):
        print(f"[工作流管理] workflow_meta.json 不存在，创建默认结构")
        default_meta = {"works": {}}
        save_workflow_meta(default_meta)
        return default_meta
    
    try:
        with open(meta_file, 'r', encoding='utf-8') as f:
            meta = json.load(f)
        
        if not isinstance(meta, dict) or 'works' not in meta:
            print(f"[工作流管理] workflow_meta.json 格式错误，重建")
            meta = {"works": {}}
            save_workflow_meta(meta)
        
        return meta
        
    except Exception as e:
        print(f"[工作流管理] 加载失败: {e}，使用默认结构")
        return {"works": {}}


def save_workflow_meta(meta):
    """
    保存工作流元数据
    
    Args:
        meta: 工作流元数据字典
    """
    meta_file = get_workflow_meta_path()
    
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(meta_file), exist_ok=True)
        
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        
        print(f"[工作流管理] 成功保存 workflow_meta.json")
        
    except Exception as e:
        print(f"[工作流管理] 保存失败: {e}")


# ==================== Work ID 生成 ====================
def generate_work_id(work):
    """
    为成果生成唯一ID
    
    Args:
        work: 成果数据字典
    
    Returns:
        str: 唯一ID（基于 char_id + timestamp）
    """
    char_id = work.get('char_id', 'unknown')
    timestamp = work.get('timestamp', '').replace(' ', '_').replace(':', '-')
    return f"{char_id}_{timestamp}"


# ==================== Workflow History 初始化 ====================
def ensure_workflow_history(work_id, work_data, workflow_meta):
    """
    确保成果有 workflow_history，如果没有则自动初始化
    
    Args:
        work_id: 成果唯一ID
        work_data: 成果数据字典
        workflow_meta: 工作流元数据字典
    
    Returns:
        list: workflow_history 列表
    """
    works_meta = workflow_meta.get('works', {})
    
    # 检查是否已有记录
    if work_id in works_meta:
        work_meta = works_meta[work_id]
        if 'workflow_history' in work_meta and work_meta['workflow_history']:
            return work_meta['workflow_history']
    
    # 首次访问，自动初始化
    print(f"[工作流管理] 首次访问成果 {work_id}，自动初始化 workflow_history")
    
    # 获取成果创建时间
    timestamp_str = work_data.get('timestamp', '')
    try:
        # 尝试解析时间字符串并转换为 ISO 格式
        dt = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
        iso_time = dt.isoformat()
    except:
        # 如果解析失败，使用当前时间
        iso_time = datetime.now().isoformat()
    
    # 创建初始记录
    initial_history = [
        {
            "role": "author",
            "action": "创作完成",
            "time": iso_time,
            "comment": ""
        }
    ]
    
    # 保存到元数据
    if work_id not in works_meta:
        works_meta[work_id] = {}
    
    works_meta[work_id]['workflow_history'] = initial_history
    
    # 同步 status 字段（如果有）
    if 'status' in work_data:
        works_meta[work_id]['status'] = work_data['status']
    
    workflow_meta['works'] = works_meta
    save_workflow_meta(workflow_meta)
    
    return initial_history


# ==================== 获取工作履历 ====================
def get_workflow_timeline(work_id):
    """
    获取成果的工作履历时间线（按时间倒序）
    
    Args:
        work_id: 成果唯一ID
    
    Returns:
        list: 按时间倒序排列的工作履历列表
    """
    workflow_meta = load_workflow_meta()
    works_meta = workflow_meta.get('works', {})
    
    if work_id not in works_meta:
        return []
    
    work_meta = works_meta[work_id]
    history = work_meta.get('workflow_history', [])
    
    # 按时间倒序排列
    sorted_history = sorted(
        history,
        key=lambda x: x.get('time', ''),
        reverse=True
    )
    
    return sorted_history


# ==================== HTML 时间线渲染 ====================
def render_workflow_timeline(workflow_history):
    """
    渲染美观的时间轴HTML
    
    Args:
        workflow_history: 工作履历列表
    
    Returns:
        str: HTML字符串
    """
    if not workflow_history:
        return '''
        <div style="text-align: center; color: #999; padding: 20px;">
            <p>暂无工作履历记录</p>
        </div>
        '''
    
    # 角色图标映射
    role_icons = {
        'author': '✍️',
        'editor': '📝',
        'illustrator': '🎨',
        'designer': '📐',
        'publisher': '✅',
        'admin': '⚙️'
    }
    
    # 构建时间线HTML
    timeline_items = []
    for i, record in enumerate(workflow_history):
        role = record.get('role', 'unknown')
        action = record.get('action', '未知操作')
        time_str = record.get('time', '')
        comment = record.get('comment', '')
        
        # 格式化时间显示
        try:
            dt = datetime.fromisoformat(time_str)
            display_time = dt.strftime('%Y年%m月%d日 %H:%M')
        except:
            display_time = time_str
        
        # 获取角色图标
        icon = role_icons.get(role, '👤')
        
        # 转义HTML特殊字符
        action = action.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        comment = comment.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        
        # 构建单个时间线条目
        item_html = f'''
        <div class="timeline-item" style="
            position: relative;
            padding-left: 30px;
            margin-bottom: 20px;
            border-left: 2px solid #ddd;
        ">
            <div style="
                position: absolute;
                left: -10px;
                top: 0;
                width: 20px;
                height: 20px;
                border-radius: 50%;
                background: #4CAF50;
                border: 3px solid white;
                box-shadow: 0 0 0 2px #4CAF50;
            "></div>
            <div style="
                background: #f9f9f9;
                padding: 12px 15px;
                border-radius: 6px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            ">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px;">
                    <span style="font-weight: bold; color: #333; font-size: 14px;">
                        {icon} {action}
                    </span>
                    <span style="color: #999; font-size: 12px;">
                        🕒 {display_time}
                    </span>
                </div>
                {f'<p style="margin: 5px 0 0 0; color: #666; font-size: 13px; line-height: 1.5;">{comment}</p>' if comment else ''}
            </div>
        </div>
        '''
        timeline_items.append(item_html)
    
    # 组合完整的时间线
    timeline_html = f'''
    <div style="margin-top: 20px; padding: 15px; background: white; border-radius: 8px;">
        <h4 style="margin: 0 0 15px 0; color: #333; font-size: 16px; border-bottom: 2px solid #4CAF50; padding-bottom: 8px;">
            📋 工作履历时间线
        </h4>
        <div class="workflow-timeline">
            {''.join(timeline_items)}
        </div>
    </div>
    '''
    
    return timeline_html


# ==================== 状态变更管理 ====================
def change_work_status(work_id, new_status, role="author", action="提交审核", comment=""):
    """
    通用状态变更函数
    
    Args:
        work_id: 成果ID
        new_status: 新状态（draft/review/illustration/layout/published）
        role: 操作角色（默认author）
        action: 操作描述（默认"提交审核"）
        comment: 备注信息（可选）
    
    Returns:
        bool: 是否成功
    """
    try:
        print(f"[工作流管理] 变更状态: {work_id} → {new_status}")
        
        # 加载元数据
        meta = load_workflow_meta()
        
        # 确保 works 节点存在
        if "works" not in meta:
            meta["works"] = {}
        
        # 确保该作品节点存在
        if work_id not in meta["works"]:
            meta["works"][work_id] = {
                "status": "draft",
                "workflow_history": []
            }
        
        # 更新状态
        old_status = meta["works"][work_id].get("status", "draft")
        meta["works"][work_id]["status"] = new_status
        
        # 添加工作流记录
        now = datetime.now().isoformat()
        workflow_record = {
            "role": role,
            "action": action,
            "time": now,
            "comment": comment if comment else f"从 {old_status} 变更为 {new_status}"
        }
        meta["works"][work_id]["workflow_history"].append(workflow_record)
        
        # 保存
        save_workflow_meta(meta)
        
        print(f"[工作流管理] 状态变更成功: {old_status} → {new_status}")
        
        # 同时更新 works.json（确保数据源一致性）
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            works_file = os.path.join(current_dir, "..", "data", "works.json")
            
            if os.path.exists(works_file):
                with open(works_file, 'r', encoding='utf-8') as f:
                    works = json.load(f)
                
                # 通过时间戳匹配成果（work_id基于时间戳生成）
                # work_id 格式: "{char_id}_{YYYY-MM-DD_HH-MM-SS}"
                # 例如: "libai_2026-05-26_23-27-21"
                
                # 正确提取时间戳部分（去掉第一个下划线前的char_id）
                if '_' in work_id:
                    # 找到第一个下划线的位置
                    first_underscore = work_id.index('_')
                    work_timestamp_encoded = work_id[first_underscore + 1:]  # "2026-05-26_23-27-21"
                    
                    # 将编码格式转换回原始格式
                    # 步骤1: 将第一个下划线替换为空格（分隔日期和时间）
                    # "2026-05-26_23-27-21" → "2026-05-26 23-27-21"
                    date_part, time_part = work_timestamp_encoded.split('_', 1)
                    
                    # 步骤2: 将时间部分的连字符替换为冒号
                    # "23-27-21" → "23:27:21"
                    time_part_converted = time_part.replace('-', ':')
                    
                    # 步骤3: 拼接回完整时间戳
                    work_timestamp = f"{date_part} {time_part_converted}"  # "2026-05-26 23:27:21"
                else:
                    work_timestamp = work_id
                
                updated = False
                for work in works:
                    work_ts = work.get('timestamp', '')
                    # 精确匹配时间戳
                    if work_ts == work_timestamp:
                        work['status'] = new_status
                        updated = True
                        print(f"[工作流管理] 已同步更新 works.json: {work.get('char_name', '未知')} status={new_status}")
                        print(f"[工作流管理] DEBUG: work_id={work_id}, work_timestamp={work_timestamp}, work_ts={work_ts}")
                        break
                
                if not updated:
                    print(f"[工作流管理] 警告：未在 works.json 中找到匹配的成果")
                    print(f"[工作流管理] DEBUG: 期望的时间戳='{work_timestamp}'")
                    print(f"[工作流管理] DEBUG: works.json中的所有时间戳: {[w.get('timestamp') for w in works[:3]]}")

                if updated:
                    # 保存 works.json
                    with open(works_file, 'w', encoding='utf-8') as f:
                        json.dump(works, f, ensure_ascii=False, indent=2)
                    print(f"[工作流管理] works.json 保存成功")
                else:
                    print(f"[工作流管理] 警告：未在 works.json 中找到匹配的成果")
            else:
                print(f"[工作流管理] 警告：works.json 不存在")
        except Exception as e:
            print(f"[工作流管理] 警告：同步更新 works.json 失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"[工作流管理] 状态变更失败: {e}")
        return False


def delete_work_from_meta(work_id):
    """
    从元数据中删除成果记录，并在 works.json 中标记为已删除（软删除）
    
    Args:
        work_id: 成果ID
    
    Returns:
        bool: 是否成功
    """
    try:
        print(f"[工作流管理] 删除成果: {work_id}")
        
        # 加载元数据
        meta = load_workflow_meta()
        
        # 检查是否存在
        if work_id not in meta.get("works", {}):
            print(f"[工作流管理] 成果不存在: {work_id}")
            return False
        
        # 删除元数据记录
        del meta["works"][work_id]
        
        # 保存元数据
        save_workflow_meta(meta)
        
        print(f"[工作流管理] 元数据删除成功")
        
        # 同时在 works.json 中标记为已删除（软删除）
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            works_file = os.path.join(current_dir, "..", "data", "works.json")
            
            if os.path.exists(works_file):
                with open(works_file, 'r', encoding='utf-8') as f:
                    works = json.load(f)
                
                # 通过时间戳匹配成果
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
                
                updated = False
                for work in works:
                    work_ts = work.get('timestamp', '')
                    # 精确匹配时间戳
                    if work_ts == work_timestamp:
                        work['deleted'] = True
                        updated = True
                        print(f"[工作流管理] 已在 works.json 中标记为已删除: {work.get('char_name', '未知')}")
                        print(f"[工作流管理] DEBUG: work_id={work_id}, work_timestamp={work_timestamp}, work_ts={work_ts}")
                        break
                
                if not updated:
                    print(f"[工作流管理] 警告：未在 works.json 中找到匹配的成果")
                    print(f"[工作流管理] DEBUG: 期望的时间戳='{work_timestamp}'")

                if updated:
                    # 保存 works.json
                    with open(works_file, 'w', encoding='utf-8') as f:
                        json.dump(works, f, ensure_ascii=False, indent=2)
                    print(f"[工作流管理] works.json 保存成功")
                else:
                    print(f"[工作流管理] 警告：未在 works.json 中找到匹配的成果")
            else:
                print(f"[工作流管理] 警告：works.json 不存在")
        except Exception as e:
            print(f"[工作流管理] 警告：标记 works.json 失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"[工作流管理] 删除失败: {e}")
        return False












