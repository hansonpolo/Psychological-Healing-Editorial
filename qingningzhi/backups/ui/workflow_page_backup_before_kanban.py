"""
工作中心页面模块 - 基于状态的成果管理工作流

功能：
1. 5个标签页：待创作、待审核、待插图、待排版、已完成
2. 从现有成果库读取所有成果
3. 自动为旧数据补充status字段（内存级别，不修改文件）
4. 卡片式展示成果信息
5. 点击卡片进入成果详情页
6. 详情页底部显示工作履历时间线
7. 生成今日日报

设计原则：
- 零侵入：不修改任何现有成果保存逻辑
- 向后兼容：旧数据自动默认draft状态
- 独立模块：所有代码在此文件中实现
"""

import os
import json
from datetime import datetime

# 导入工作流历史管理模块
from ui.workflow_history_manager import (
    load_workflow_meta,
    ensure_workflow_history,
    get_workflow_timeline,
    render_workflow_timeline,
    generate_work_id
)

# 导入日报生成服务模块
from services.daily_report_generator import generate_daily_report, has_today_report, get_today_report_path

# 导入副主编审核服务模块
from services.editor_review_service import (
    generate_review,
    approve_work,
    reject_work,
    get_visual_standard
)

# ==================== 状态映射配置 ====================
STATUS_MAP = {
    'draft': {
        'label': '待创作',
        'color': '#FFA500',
        'icon': '📝',
        'description': '初始草稿状态'
    },
    'review': {
        'label': '待审核',
        'color': '#1E90FF',
        'icon': '👁️',
        'description': '等待审核中'
    },
    'illustration': {
        'label': '待插图',
        'color': '#9370DB',
        'icon': '🎨',
        'description': '等待插图设计'
    },
    'layout': {
        'label': '待排版',
        'color': '#FF6347',
        'icon': '📐',
        'description': '等待版面排版'
    },
    'published': {
        'label': '已完成',
        'color': '#32CD32',
        'icon': '✅',
        'description': '已发布完成'
    }
}


# ==================== 数据加载与初始化 ====================
def load_works_with_status():
    """
    加载所有成果并自动补充status字段（仅在内存中）
    不修改原始JSON文件，保证零侵入
    
    Returns:
        list: 包含status字段的成果列表
    """
    # 获取works.json路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    works_file = os.path.join(current_dir, "..", "data", "works.json")
    
    if not os.path.exists(works_file):
        print(f"[工作中心] works.json文件不存在: {works_file}")
        return []
    
    try:
        with open(works_file, 'r', encoding='utf-8') as f:
            works = json.load(f)
        
        if not isinstance(works, list):
            print("[工作中心] works.json格式错误，应为数组")
            return []
        
        # 为每个成果补充status字段（内存级别）
        for work in works:
            if 'status' not in work:
                work['status'] = 'draft'  # 旧数据默认草稿状态
                print(f"[工作中心] 为成果 {work.get('char_name', '未知')} 自动补充status='draft'")
        
        print(f"[工作中心] 成功加载 {len(works)} 条成果")
        return works
        
    except Exception as e:
        print(f"[工作中心] 加载成果失败: {e}")
        return []


# ==================== 成果分类 ====================
def categorize_works_by_status(works):
    """
    按状态分类成果
    
    Args:
        works: 成果列表
    
    Returns:
        dict: 按状态分组的成果字典
    """
    categorized = {
        'draft': [],
        'review': [],
        'illustration': [],
        'layout': [],
        'published': []
    }
    
    for work in works:
        status = work.get('status', 'draft')
        if status in categorized:
            categorized[status].append(work)
        else:
            # 未知状态归类到draft
            categorized['draft'].append(work)
    
    return categorized


# ==================== HTML卡片渲染 ====================
def render_work_card(work, index):
    """
    渲染单个成果卡片为HTML
    
    Args:
        work: 成果数据字典
        index: 成果在列表中的索引
    
    Returns:
        str: HTML字符串
    """
    status_info = STATUS_MAP.get(work['status'], STATUS_MAP['draft'])
    
    # 提取标题（取内容前50字符）
    content = work.get('content', '')
    title = content[:50].replace('\n', ' ').strip()
    if len(content) > 50:
        title += '...'
    
    # 转义HTML特殊字符
    title = title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
    char_name = work.get('char_name', '未知').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    role = work.get('role', '未分配').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    timestamp = work.get('timestamp', '未知时间')
    
    card_html = f'''
    <div class="work-card" 
         data-index="{index}"
         style="
            border: 2px solid {status_info['color']};
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
            background: white;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
         "
         onmouseover="this.style.boxShadow='0 4px 12px rgba(0,0,0,0.15)'; this.style.transform='translateY(-2px)'" 
         onmouseout="this.style.boxShadow='0 2px 4px rgba(0,0,0,0.05)'; this.style.transform='translateY(0)'">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div style="flex: 1;">
                <h4 style="margin: 0 0 8px 0; color: #333; font-size: 16px; font-weight: bold;">
                    {char_name}
                </h4>
                <p style="margin: 0 0 5px 0; color: #666; font-size: 14px;">
                    {role}
                </p>
                <p style="margin: 0; color: #999; font-size: 12px; line-height: 1.5;">
                    {title}
                </p>
            </div>
            <div style="text-align: right; min-width: 120px;">
                <span style="
                    display: inline-block;
                    background: {status_info['color']};
                    color: white;
                    padding: 6px 14px;
                    border-radius: 15px;
                    font-size: 13px;
                    font-weight: bold;
                    margin-bottom: 8px;
                ">
                    {status_info['icon']} {status_info['label']}
                </span>
                <p style="margin: 0; color: #999; font-size: 12px;">
                    🕒 {timestamp}
                </p>
            </div>
        </div>
    </div>
    '''
    return card_html


def render_empty_state(status_key):
    """渲染空状态提示"""
    status_info = STATUS_MAP.get(status_key, STATUS_MAP['draft'])
    return f'''
    <div style="text-align: center; color: #999; padding: 60px 20px;">
        <div style="font-size: 48px; margin-bottom: 15px;">{status_info['icon']}</div>
        <p style="font-size: 16px; margin: 0;">暂无{status_info['label']}的成果</p>
        <p style="font-size: 13px; margin-top: 8px; color: #bbb;">去聊天工作区创作一些内容吧！</p>
    </div>
    '''


# ==================== 详情页展示 ====================
def get_work_detail(index):
    """
    获取成果详情
    
    Args:
        index: 成果索引
    
    Returns:
        tuple: (visible, title_markdown, content_text, status_badge_html, timeline_html, show_review_buttons)
    """
    works = load_works_with_status()
    
    if index is None or index >= len(works):
        return False, "", "", "", "", False
    
    work = works[index]
    status_info = STATUS_MAP.get(work['status'], STATUS_MAP['draft'])
    
    # 生成work_id并初始化workflow_history
    work_id = generate_work_id(work)
    workflow_meta = load_workflow_meta()
    workflow_history = ensure_workflow_history(work_id, work, workflow_meta)
    
    # 构建标题
    title = f"### {work.get('char_name', '未知')} - {work.get('role', '未分配')}\n\n**创建时间**: {work.get('timestamp', '未知')}\n\n**当前状态**: {status_info['icon']} {status_info['label']}"
    
    # 获取内容
    content = work.get('content', '无内容')
    
    # 构建状态徽章HTML
    badge_html = f'''
    <div style="
        display: inline-block;
        background: {status_info['color']};
        color: white;
        padding: 8px 20px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: bold;
        margin: 10px 0;
    ">
        {status_info['icon']} {status_info['label']} - {status_info['description']}
    </div>
    '''
    
    # 渲染工作履历时间线
    timeline_html = render_workflow_timeline(workflow_history)
    
    # 判断是否显示审核按钮（仅 status=review 时显示）
    show_review_buttons = (work.get('status') == 'review')
    
    return True, title, content, badge_html, timeline_html, show_review_buttons


def show_work_detail(selected_value):
    """显示选中成果的详情"""
    if not selected_value:
        return gr.update(visible=False), "", "", "", "", gr.update(visible=False), ""
    
    works = load_works_with_status()
    
    # 从选择值中提取索引（通过匹配时间戳）
    selected_index = None
    for i, work in enumerate(works):
        choice_str = f"{work.get('char_name', '未知')} - {work.get('role', '未分配')} ({work.get('timestamp', '')})"
        if choice_str == selected_value:
            selected_index = i
            break
    
    if selected_index is None:
        return gr.update(visible=False), "", "", "", "", gr.update(visible=False), ""
    
    # 获取详情
    visible, title, content, badge_html, timeline_html, show_review_buttons = get_work_detail(selected_index)
    
    return (
        gr.update(visible=True),
        title,
        content,
        badge_html,
        timeline_html,
        gr.update(visible=show_review_buttons),
        ""  # 清空审核结果
    )

# ==================== Gradio页面创建 ====================
def create_workflow_page():
    """
    创建工作中心页面
    
    Returns:
        gr.TabItem: 工作中心标签页
    """
    import gradio as gr
    
    with gr.TabItem("📊 工作中心"):
        gr.Markdown("## 📊 工作中心 - 成果管理工作流")
        gr.Markdown("---")
        
        # 5个状态标签页
        with gr.Tabs():
            # Tab 1: 待创作
            with gr.TabItem("📝 待创作"):
                draft_html = gr.HTML(render_empty_state('draft'))
            
            # Tab 2: 待审核
            with gr.TabItem("👁️ 待审核"):
                review_html = gr.HTML(render_empty_state('review'))
            
            # Tab 3: 待插图
            with gr.TabItem("🎨 待插图"):
                illustration_html = gr.HTML(render_empty_state('illustration'))
            
            # Tab 4: 待排版
            with gr.TabItem("📐 待排版"):
                layout_html = gr.HTML(render_empty_state('layout'))
            
            # Tab 5: 已完成
            with gr.TabItem("✅ 已完成"):
                published_html = gr.HTML(render_empty_state('published'))
        
        # 隐藏的状态变量，用于跟踪选中的成果
        selected_work_index = gr.State(None)
        
        # === 新增：日报生成区域 ===
        gr.Markdown("---")
        with gr.Row():
            generate_report_btn = gr.Button("📝 生成今日日报", variant="primary", size="lg")
            refresh_report_btn = gr.Button("🔄 刷新日报", variant="secondary", size="md")
        
        report_output = gr.Markdown(label="今日日报", visible=False)
        # === 日报生成区域结束 ===
        
        # 成果选择器（用于手动选择查看）
        with gr.Row():
            work_selector = gr.Dropdown(
                label="选择要查看的成果",
                choices=[],
                value=None,
                interactive=True
            )
            view_detail_btn = gr.Button("👁️ 查看详情", variant="primary")
        
        # 成果详情面板（Modal形式）
        with gr.Column(visible=False) as detail_modal:
            gr.Markdown("---")
            detail_title = gr.Markdown("")
            detail_status_badge = gr.HTML("")
            detail_content = gr.Textbox(
                label="成果内容",
                lines=15,
                interactive=False
            )
            detail_timeline = gr.HTML("")  # 新增：工作履历时间线展示
            
            # === 新增：审核按钮区域（仅 status=review 时显示）===
            with gr.Row(visible=False) as review_buttons_row:
                approve_btn = gr.Button("✅ 审核通过", variant="primary", size="md")
                reject_btn = gr.Button("❌ 退回修改", variant="stop", size="md")
            
            review_result_output = gr.Markdown(label="审核结果", visible=False)
            # === 审核按钮区域结束 ===
            
            with gr.Row():
                close_detail_btn = gr.Button("✖️ 关闭详情", variant="secondary", size="lg")

        # ==================== 事件绑定 ====================
        def update_all_tabs():
            """更新所有Tab的内容"""
            works = load_works_with_status()
            categorized = categorize_works_by_status(works)
            
            results = []
            for status_key in ['draft', 'review', 'illustration', 'layout', 'published']:
                status_works = categorized[status_key]
                if status_works:
                    cards_html = ''.join([
                        render_work_card(w, idx) 
                        for idx, w in enumerate(works) 
                        if w.get('status') == status_key
                    ])
                    results.append(gr.update(value=cards_html))
                else:
                    results.append(gr.update(value=render_empty_state(status_key)))
            
            # 同时更新下拉选择器
            work_choices = [f"{w.get('char_name', '未知')} - {w.get('role', '未分配')} ({w.get('timestamp', '')})" for w in works]
            selector_update = gr.update(choices=work_choices)
            
            return results + [selector_update]
        
        def show_work_detail(selected_value):
            """显示选中成果的详情"""
            if not selected_value:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), ""
            
            works = load_works_with_status()
            
            # 从选择值中提取索引（通过匹配时间戳）
            selected_index = None
            for i, work in enumerate(works):
                choice_str = f"{work.get('char_name', '未知')} - {work.get('role', '未分配')} ({work.get('timestamp', '')})"
                if choice_str == selected_value:
                    selected_index = i
                    break
            
            if selected_index is None:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), ""
            
            # 获取详情
            visible, title, content, badge_html, timeline_html, show_review_buttons = get_work_detail(selected_index)
            
            return (
                gr.update(visible=True),
                title,
                content,
                badge_html,
                timeline_html,
                gr.update(visible=show_review_buttons),
                ""  # 清空审核结果
            )

        # === 新增：日报生成事件处理 ===
        def generate_report_handler():
            """生成今日日报"""
            success, content, file_path = generate_daily_report()
            
            if success:
                return gr.update(value=content, visible=True)
            else:
                return gr.update(value=content, visible=True)
        
        def refresh_report_handler():
            """刷新显示今日日报（如果存在）"""
            if has_today_report():
                file_path = get_today_report_path()
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    return gr.update(value=content, visible=True)
                except Exception as e:
                    return gr.update(value=f"❌ 读取日报失败: {e}", visible=True)
            else:
                return gr.update(value="📝 今日尚未生成日报，请点击'生成今日日报'按钮", visible=False)
        
        # 生成日报按钮
        generate_report_btn.click(
            fn=generate_report_handler,
            inputs=[],
            outputs=[report_output]
        )
        
        # 刷新日报按钮
        refresh_report_btn.click(
            fn=refresh_report_handler,
            inputs=[],
            outputs=[report_output]
        )
        # === 日报生成事件处理结束 ===
        
        # === 新增：审核按钮事件处理 ===
        def handle_approve(selected_value):
            """审核通过处理"""
            if not selected_value:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), "❌ 未选择成果"
            
            works = load_works_with_status()
            
            # 查找选中的成果
            selected_work = None
            work_id = None
            for work in works:
                choice_str = f"{work.get('char_name', '未知')} - {work.get('role', '未分配')} ({work.get('timestamp', '')})"
                if choice_str == selected_value:
                    selected_work = work
                    work_id = generate_work_id(work)
                    break
            
            if not selected_work:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), "❌ 未找到成果"
            
            # 调用 AI 生成审核结果
            title = selected_work.get('char_name', '未知')
            author = selected_work.get('char_name', '未知')
            content = selected_work.get('content', '')
            
            review_result = generate_review(title, author, content)
            
            if not review_result:
                return gr.update(visible=True), "", "", "", "", gr.update(visible=False), "❌ AI 审核失败，请检查 Ollama 服务"
            
            # 构建视觉规范
            visual_standard = {
                "style": review_result.get("style", "国风治愈"),
                "color": review_result.get("color", "暖黄色"),
                "composition": review_result.get("composition", "留白充足")
            }
            
            # 执行审核通过操作
            success = approve_work(work_id, visual_standard)
            
            if success:
                result_text = f"""✅ **审核通过**

**视觉规范**：
- 🎨 视觉风格：{visual_standard['style']}
- 🌈 统一色调：{visual_standard['color']}
- 📐 构图要求：{visual_standard['composition']}

状态已更新为：**待插图**
"""
                # 刷新详情页
                visible, title_md, content_text, badge_html, timeline_html, show_review_buttons = get_work_detail(works.index(selected_work))
                
                return (
                    gr.update(visible=True),
                    title_md,
                    content_text,
                    badge_html,
                    timeline_html,
                    gr.update(visible=False),  # 隐藏审核按钮（状态已变更）
                    result_text
                )
            else:
                return gr.update(visible=True), "", "", "", "", gr.update(visible=True), "❌ 审核通过失败"
        
        def handle_reject(selected_value):
            """退回修改处理"""
            if not selected_value:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), "❌ 未选择成果"
            
            works = load_works_with_status()
            
            # 查找选中的成果
            selected_work = None
            work_id = None
            for work in works:
                choice_str = f"{work.get('char_name', '未知')} - {work.get('role', '未分配')} ({work.get('timestamp', '')})"
                if choice_str == selected_value:
                    selected_work = work
                    work_id = generate_work_id(work)
                    break
            
            if not selected_work:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), "❌ 未找到成果"
            
            # 执行退回修改操作
            success = reject_work(work_id)
            
            if success:
                result_text = "❌ **退回修改**\n\n状态已更新为：**待创作**\n\n请作者进一步完善作品。"
                
                # 刷新详情页
                visible, title_md, content_text, badge_html, timeline_html, show_review_buttons = get_work_detail(works.index(selected_work))
                
                return (
                    gr.update(visible=True),
                    title_md,
                    content_text,
                    badge_html,
                    timeline_html,
                    gr.update(visible=False),  # 隐藏审核按钮（状态已变更）
                    result_text
                )
            else:
                return gr.update(visible=True), "", "", "", "", gr.update(visible=True), "❌ 退回修改失败"
        
        # 审核通过按钮
        approve_btn.click(
            fn=handle_approve,
            inputs=[work_selector],
            outputs=[detail_modal, detail_title, detail_content, detail_status_badge, detail_timeline, review_buttons_row, review_result_output]
        )
        
        # 退回修改按钮
        reject_btn.click(
            fn=handle_reject,
            inputs=[work_selector],
            outputs=[detail_modal, detail_title, detail_content, detail_status_badge, detail_timeline, review_buttons_row, review_result_output]
        )
        # === 审核按钮事件处理结束 ===
        
        # 为每个Tab的HTML组件添加点击事件（通过JavaScript桥接）
        # 注意：由于Gradio限制，这里使用State变量追踪

        # 刷新按钮（手动触发）
        refresh_btn = gr.Button("🔄 刷新成果列表", variant="primary", size="md")
        refresh_btn.click(
            fn=update_all_tabs,
            inputs=[],
            outputs=[draft_html, review_html, illustration_html, layout_html, published_html, work_selector]
        )
        
        # 查看详情按钮
        view_detail_btn.click(
            fn=show_work_detail,
            inputs=[work_selector],
            outputs=[detail_modal, detail_title, detail_content, detail_status_badge, detail_timeline, review_buttons_row, review_result_output]
        )
        
        # 关闭详情按钮
        close_detail_btn.click(
            fn=lambda: (gr.update(visible=False), None),
            inputs=[],
            outputs=[detail_modal, selected_work_index]
        )
        
        # 注意：Gradio没有内置的页面加载事件，用户需要手动点击刷新按钮
        # 或者可以在应用启动时调用一次update_all_tabs()
        
        # 自动初始化：在页面创建时立即刷新一次
        initial_results = update_all_tabs()
        # 由于Gradio的限制，我们无法在创建时直接设置HTML值
        # 用户需要手动点击"刷新成果列表"按钮或选择成果查看
    
    return None  # 返回None，因为Tab已在内部创建
