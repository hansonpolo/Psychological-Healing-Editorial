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
import gradio as gr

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
    get_visual_standard,
    submit_for_review,
    delete_work
)

from services.illustration_service import (
    build_illustration_prompt,
    generate_illustration_plan,
    get_illustration_plan,
    save_illustration_plan
)

# 导入SD服务模块
from services.sd_service import get_local_sd_models, generate_image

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
        
        # 过滤掉已删除的成果（软删除）
        works = [w for w in works if not w.get('deleted', False)]
        
        print(f"[工作中心] 成功加载 {len(works)} 条成果（已过滤已删除项）")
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
        tuple: (
            visible,
            title_markdown,
            content_text,
            status_badge_html,
            timeline_html,
            show_review_buttons,
            show_submit_button,
            show_delete_button,
            review_html,
            show_illustration_panel,
            artist_name,
            illustration_theme,
            illustration_composition,
            illustration_color,
            illustration_light,
            illustration_sd_prompt,
            illustration_negative_prompt
        )
    """
    works = load_works_with_status()
    
    if index is None or index >= len(works):
        return (
            False,
            "",
            "",
            "",
            "",
            False,
            False,
            False,
            "",
            False,
            "国风默认",
            "",
            "",
            "",
            "",
            "",
            ""
        )
    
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
    
    # 判断是否显示提交审核按钮（仅 status=draft 时显示）
    show_submit_button = (work.get('status') == 'draft')
    
    # 判断是否显示删除按钮（仅 status=draft 时显示）
    show_delete_button = (work.get('status') == 'draft')
    
    # 从 workflow_meta.json 读取审核结果
    review_html = ""
    if work['status'] == 'review':
        try:
            review_result_data = workflow_meta.get("works", {}).get(work_id, {}).get("review_result")
            if review_result_data:
                # 格式化审核结果
                review_html = "### 📝 AI审核意见\n\n"
                if isinstance(review_result_data, dict):
                    for key, value in review_result_data.items():
                        if key != 'raw_output':  # 跳过原始输出
                            review_html += f"**{key}**: {value}\n\n"
                else:
                    review_html += str(review_result_data)
        except Exception as e:
            print(f"[工作中心] 读取审核结果失败: {e}")

    # 插图方案展示条件：仅当状态为 illustration 且已有 visual_standard 时显示
    illustration_plan = {
        "artist_name": "国风默认",
        "theme": "",
        "composition": "",
        "color": "",
        "light": "",
        "sd_prompt": "",
        "negative_prompt": ""
    }
    show_illustration_panel = False
    if work.get('status') == 'illustration':
        visual_standard = get_visual_standard(work_id)
        if visual_standard:
            show_illustration_panel = True
            stored_plan = get_illustration_plan(work_id)
            if stored_plan:
                illustration_plan.update(stored_plan)

    return (
        True,
        title,
        content,
        badge_html,
        timeline_html,
        show_review_buttons,
        show_submit_button,
        show_delete_button,
        review_html,
        show_illustration_panel,
        illustration_plan["artist_name"],
        illustration_plan["theme"],
        illustration_plan["composition"],
        illustration_plan["color"],
        illustration_plan["light"],
        illustration_plan["sd_prompt"],
        illustration_plan["negative_prompt"]
    )


def show_work_detail(selected_value):
    """显示选中成果的详情"""
    if not selected_value:
        return (
            gr.update(visible=False),
            "",
            "",
            "",
            "",
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
            gr.update(visible=False),
            gr.update(value="国风默认"),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value="")
        )

    works = load_works_with_status()
    
    # 从选择值中提取索引（通过匹配时间戳）
    selected_index = None
    for i, work in enumerate(works):
        choice_str = f"{work.get('char_name', '未知')} - {work.get('role', '未分配')} ({work.get('timestamp', '')})"
        if choice_str == selected_value:
            selected_index = i
            break
    
    if selected_index is None:
        return (
            gr.update(visible=False),
            "",
            "",
            "",
            "",
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
            gr.update(visible=False),
            gr.update(value="国风默认"),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value="")
        )
    
    # 获取详情（现在返回9个值）
    visible, title, content, badge_html, timeline_html, show_review_buttons, show_submit_button, show_delete_button, review_html, show_illustration_panel, artist_name, illustration_theme, illustration_composition, illustration_color, illustration_light, illustration_sd_prompt, illustration_negative_prompt = get_work_detail(selected_index)

    return (
        gr.update(visible=True),
        title,
        content,
        badge_html,
        timeline_html,
        gr.update(visible=show_review_buttons),
        gr.update(visible=show_submit_button),
        gr.update(visible=show_delete_button),
        review_html,
        gr.update(visible=show_illustration_panel),
        gr.update(value=artist_name),
        gr.update(value=illustration_theme),
        gr.update(value=illustration_composition),
        gr.update(value=illustration_color),
        gr.update(value=illustration_light),
        gr.update(value=illustration_sd_prompt),
        gr.update(value=illustration_negative_prompt)
    )

# ==================== Gradio页面创建 ====================
def create_workflow_page():
    """
    创建工作中心页面（五列静态卡片布局）
    
    Returns:
        gr.TabItem: 工作中心标签页
    """
    with gr.TabItem("📊 工作中心"):
        # === 移除JavaScript桥接脚本，改用纯Gradio方式 ===
        
        gr.Markdown("## 📊 工作中心 - 成果管理工作流")
        gr.Markdown("---")
        
        # === 新增：全局统计区域 ===
        with gr.Row():
            with gr.Column(scale=1):
                pending_total = gr.Markdown("### 📋 待办总数：**0**", elem_id="pending_total")
            with gr.Column(scale=1):
                today_completed = gr.Markdown("### ✅ 今日完成：**0**", elem_id="today_completed")
        
        gr.Markdown("---")
        
        # === 五列静态卡片布局 ===
        with gr.Row():
            # 第1列：待创作
            with gr.Column(scale=1, min_width=200):
                gr.Markdown("### 📝 待创作")
                draft_html = gr.HTML(render_empty_state('draft'), elem_id="draft_column")
            
            # 第2列：待审核
            with gr.Column(scale=1, min_width=200):
                gr.Markdown("### 👁️ 待审核")
                review_html = gr.HTML(render_empty_state('review'), elem_id="review_column")
            
            # 第3列：待插图
            with gr.Column(scale=1, min_width=200):
                gr.Markdown("### 🎨 待插图")
                illustration_html = gr.HTML(render_empty_state('illustration'), elem_id="illustration_column")
            
            # 第4列：待排版
            with gr.Column(scale=1, min_width=200):
                gr.Markdown("### 📐 待排版")
                layout_html = gr.HTML(render_empty_state('layout'), elem_id="layout_column")
            
            # 第5列：已完成
            with gr.Column(scale=1, min_width=200):
                gr.Markdown("### ✅ 已完成")
                published_html = gr.HTML(render_empty_state('published'), elem_id="published_column")
        
        # 隐藏的状态变量，用于跟踪选中的成果
        selected_work_index = gr.State(None)
        
        # === 日报生成区域 ===
        gr.Markdown("---")
        with gr.Row():
            generate_report_btn = gr.Button("📝 生成今日日报", variant="primary", size="lg")
            refresh_report_btn = gr.Button("🔄 刷新日报", variant="secondary", size="md")
        
        report_output = gr.Markdown(label="今日日报", visible=False)
        # === 日报生成区域结束 ===
        
        # 成果选择器（用于手动选择查看）
        gr.Markdown("### 💡 操作提示：从下拉选择器选择成果，然后点击【查看详情】按钮")
        with gr.Row():
            work_selector = gr.Dropdown(
                label="选择要查看的成果",
                choices=[],
                value=None,
                interactive=True
            )
            view_detail_btn = gr.Button("👁️ 查看详情", variant="primary", size="lg")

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
            detail_timeline = gr.HTML("")  # 工作履历时间线展示
            
            # === 审核按钮区域（仅 status=review 时显示）===
            with gr.Row(visible=False) as review_buttons_row:
                approve_btn = gr.Button("✅ 审核通过", variant="primary", size="md")
                reject_btn = gr.Button("❌ 退回修改", variant="stop", size="md")
            
            review_result_output = gr.Markdown(label="审核结果", visible=False)
            # === 审核按钮区域结束 ===
            
            # === 新增：提交审核和删除按钮区域（仅 status=draft 时显示）===
            with gr.Row(visible=False) as draft_buttons_row:
                submit_review_btn = gr.Button("📤 提交审核", variant="primary", size="md")
                delete_work_btn = gr.Button("🗑️ 删除成果", variant="stop", size="md")
            
            # === 新增：插图师方案区域（仅 status=illustration 且已有 visual_standard 时显示）===
            with gr.Column(visible=False) as illustration_panel:
                gr.Markdown("### 🎨 插图师设计方案")
                illustration_artist = gr.Dropdown(
                    label="选择插图师",
                    choices=["梵高", "齐白石", "国风默认"],
                    value="国风默认",
                    interactive=True
                )
                generate_illustration_btn = gr.Button("生成插图设计方案", variant="primary", size="md")
                illustration_theme = gr.Textbox(label="插图主题", lines=2, interactive=True)
                illustration_composition = gr.Textbox(label="构图设计（含元素位置）", lines=4, interactive=True)
                illustration_color = gr.Textbox(label="色彩方案（具体色值）", lines=3, interactive=True)
                illustration_light = gr.Textbox(label="光影设计", lines=3, interactive=True)
                illustration_sd_prompt = gr.Textbox(label="Stable Diffusion Prompt", lines=4, interactive=True)
                illustration_negative_prompt = gr.Textbox(label="Negative Prompt", lines=4, interactive=True)
                save_illustration_btn = gr.Button("保存插图方案", variant="secondary", size="md")
                illustration_result_output = gr.Markdown(label="插图方案状态", visible=False)
                
                # === 新增：SD模型选择和图片生成区域 ===
                gr.Markdown("---")
                gr.Markdown("### 🖼️ SD插图生成")
                
                with gr.Row():
                    sd_model_selector = gr.Dropdown(
                        label="🖥️ 选择SD大模型",
                        choices=[],
                        value=None,
                        interactive=True,
                        scale=4
                    )
                    refresh_sd_models_btn = gr.Button("🔄 刷新模型", variant="secondary", size="sm", scale=1)
                
                generate_image_btn = gr.Button("🖼️ 生成插图", variant="primary", size="md")

                # 图片预览
                illustration_preview = gr.Image(
                    label="🖼️ 插图预览",
                    visible=False,
                    height=500
                )
            # === 插图师方案区域结束 ===

            draft_action_result = gr.Markdown(label="操作结果", visible=False)
            # === 提交审核和删除按钮区域结束 ===
            
            with gr.Row():
                close_detail_btn = gr.Button("✖️ 关闭详情", variant="secondary", size="lg")

        # ==================== 事件绑定 ====================
        def update_all_columns():
            """更新所有列的内容和全局统计"""
            works = load_works_with_status()
            categorized = categorize_works_by_status(works)
            
            # 计算全局统计
            pending_count = len(categorized['draft']) + len(categorized['review']) + \
                           len(categorized['illustration']) + len(categorized['layout'])
            
            # 计算今日完成数（published状态且今天创建）
            today = datetime.now().strftime('%Y-%m-%d')
            today_completed_count = sum(
                1 for w in categorized['published'] 
                if w.get('timestamp', '').startswith(today)
            )
            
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
            
            # 同时更新下拉选择器（隐藏）
            work_choices = [f"{w.get('char_name', '未知')} - {w.get('role', '未分配')} ({w.get('timestamp', '')})" for w in works]
            selector_update = gr.update(choices=work_choices)
            
            # 更新全局统计
            pending_stat = gr.update(value=f"### 📋 待办总数：**{pending_count}**")
            completed_stat = gr.update(value=f"### ✅ 今日完成：**{today_completed_count}**")
            
            return results + [selector_update, pending_stat, completed_stat]
        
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
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), "❌ AI 审核失败，请检查 Ollama 服务"
            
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
                # 刷新详情页（get_work_detail返回17个值）
                visible, title_md, content_text, badge_html, timeline_html, show_review_buttons, show_submit_button, show_delete_button, review_html, show_illustration_panel, artist_name, illustration_theme, illustration_composition, illustration_color, illustration_light, illustration_sd_prompt, illustration_negative_prompt = get_work_detail(works.index(selected_work))

                # 刷新所有列的卡片布局
                draft_html_new, review_html_new, illustration_html_new, layout_html_new, published_html_new, work_selector_new, pending_total_new, today_completed_new = update_all_columns()

                return (
                    gr.update(visible=True),           # detail_modal
                    title_md,                           # detail_title
                    content_text,                       # detail_content
                    badge_html,                         # detail_status_badge
                    timeline_html,                      # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    review_html,                        # review_result_output
                    gr.update(visible=show_illustration_panel),  # illustration_panel
                    gr.update(value=artist_name),      # illustration_artist
                    gr.update(value=illustration_theme),  # illustration_theme
                    gr.update(value=illustration_composition),  # illustration_composition
                    gr.update(value=illustration_color),  # illustration_color
                    gr.update(value=illustration_light),  # illustration_light
                    gr.update(value=illustration_sd_prompt),  # illustration_sd_prompt
                    gr.update(value=illustration_negative_prompt),  # illustration_negative_prompt
                    result_text,                        # draft_action_result
                    draft_html_new,                     # draft_html
                    review_html_new,                    # review_html
                    illustration_html_new,              # illustration_html
                    layout_html_new,                    # layout_html
                    published_html_new,                 # published_html
                    work_selector_new,                  # work_selector
                    pending_total_new,                  # pending_total
                    today_completed_new                 # today_completed
                )
            else:
                return (
                    gr.update(visible=True),           # detail_modal
                    "",                                 # detail_title
                    "",                                 # detail_content
                    "",                                 # detail_status_badge
                    "",                                 # detail_timeline
                    gr.update(visible=True),          # review_buttons_row
                    "",                                 # review_result_output
                    gr.update(visible=False),          # illustration_panel
                    gr.update(value="国风默认"),       # illustration_artist
                    gr.update(value=""),               # illustration_theme
                    gr.update(value=""),               # illustration_composition
                    gr.update(value=""),               # illustration_color
                    gr.update(value=""),               # illustration_light
                    gr.update(value=""),               # illustration_sd_prompt
                    gr.update(value=""),               # illustration_negative_prompt
                    "❌ 审核通过失败",                  # draft_action_result
                    "",                                 # draft_html
                    "",                                 # review_html
                    "",                                 # illustration_html
                    "",                                 # layout_html
                    "",                                 # published_html
                    None,                               # work_selector
                    "",                                 # pending_total
                    ""                                  # today_completed
                )

        def handle_reject(selected_value):
            """退回修改处理"""
            if not selected_value:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), "", gr.update(visible=False), gr.update(value="国风默认"), gr.update(value=""), gr.update(value=""), gr.update(value=""), gr.update(value=""), gr.update(value=""), gr.update(value=""), "❌ 未选择成果"
            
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
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), "", gr.update(visible=False), gr.update(value="国风默认"), gr.update(value=""), gr.update(value=""), gr.update(value=""), gr.update(value=""), gr.update(value=""), gr.update(value=""), "❌ 未找到成果"
            
            # 执行退回修改操作
            success = reject_work(work_id)
            
            if success:
                result_text = "✅ **已退回修改**\n\n状态已更新为：**待创作**\n\n请作者重新修改后提交。"
                
                # 刷新详情页（get_work_detail返回17个值）
                visible, title_md, content_text, badge_html, timeline_html, show_review_buttons, show_submit_button, show_delete_button, review_html, show_illustration_panel, artist_name, illustration_theme, illustration_composition, illustration_color, illustration_light, illustration_sd_prompt, illustration_negative_prompt = get_work_detail(works.index(selected_work))

                # 刷新所有列的卡片布局
                draft_html_new, review_html_new, illustration_html_new, layout_html_new, published_html_new, work_selector_new, pending_total_new, today_completed_new = update_all_columns()

                return (
                    gr.update(visible=True),           # detail_modal
                    title_md,                           # detail_title
                    content_text,                       # detail_content
                    badge_html,                         # detail_status_badge
                    timeline_html,                      # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    review_html,                        # review_result_output
                    gr.update(visible=show_illustration_panel),  # illustration_panel
                    gr.update(value=artist_name),      # illustration_artist
                    gr.update(value=illustration_theme),  # illustration_theme
                    gr.update(value=illustration_composition),  # illustration_composition
                    gr.update(value=illustration_color),  # illustration_color
                    gr.update(value=illustration_light),  # illustration_light
                    gr.update(value=illustration_sd_prompt),  # illustration_sd_prompt
                    gr.update(value=illustration_negative_prompt),  # illustration_negative_prompt
                    result_text,                        # draft_action_result
                    draft_html_new,                     # draft_html
                    review_html_new,                    # review_html
                    illustration_html_new,              # illustration_html
                    layout_html_new,                    # layout_html
                    published_html_new,                 # published_html
                    work_selector_new,                  # work_selector
                    pending_total_new,                  # pending_total
                    today_completed_new                 # today_completed
                )
            else:
                return (
                    gr.update(visible=True),
                    "",
                    "",
                    "",
                    "",
                    gr.update(visible=True),
                    "",
                    gr.update(visible=False),
                    gr.update(value="国风默认"),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "❌ 退回修改失败"
                )
        
        def handle_generate_illustration(selected_value, artist_name):
            """生成插图设计方案"""
            if not selected_value:
                return (
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value="❌ 未选择成果，请先选择成果并打开详情"),
                    gr.update(visible=True)
                )

            works = load_works_with_status()
            selected_work = None
            work_id = None
            for work in works:
                choice_str = f"{work.get('char_name', '未知')} - {work.get('role', '未分配')} ({work.get('timestamp', '')})"
                if choice_str == selected_value:
                    selected_work = work
                    work_id = generate_work_id(work)
                    break

            if not selected_work:
                return (
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value="❌ 未找到成果"),
                    gr.update(visible=True)
                )

            visual_standard = get_visual_standard(work_id)
            if not visual_standard:
                return (
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value="❌ 未获取到统一视觉规范，请先完成审核"),
                    gr.update(visible=True)
                )

            plan = generate_illustration_plan(artist_name, visual_standard, selected_work.get('content', ''))
            if not plan:
                return (
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value=""),
                    gr.update(value="❌ 插图方案生成失败，请检查 Ollama 服务"),
                    gr.update(visible=True)
                )

            return (
                gr.update(value=plan.get('theme', '')),
                gr.update(value=plan.get('composition', '')),
                gr.update(value=plan.get('color', '')),
                gr.update(value=plan.get('light', '')),
                gr.update(value=plan.get('sd_prompt', '')),
                gr.update(value=plan.get('negative_prompt', '')),
                gr.update(value="✅ 已生成插图方案，请检查并保存"),
                gr.update(visible=True)
            )

        def handle_save_illustration(selected_value, artist_name, theme, composition, color, light, sd_prompt, negative_prompt):
            """保存插图方案"""
            if not selected_value:
                return (
                    gr.update(value="❌ 未选择成果，请先选择成果并打开详情"),
                    gr.update(visible=True)
                )

            works = load_works_with_status()
            selected_work = None
            work_id = None
            for work in works:
                choice_str = f"{work.get('char_name', '未知')} - {work.get('role', '未分配')} ({work.get('timestamp', '')})"
                if choice_str == selected_value:
                    selected_work = work
                    work_id = generate_work_id(work)
                    break

            if not selected_work:
                return (gr.update(value="❌ 未找到成果"), gr.update(visible=True))

            plan_data = {
                'theme': theme,
                'composition': composition,
                'color': color,
                'light': light,
                'sd_prompt': sd_prompt,
                'negative_prompt': negative_prompt
            }
            success = save_illustration_plan(work_id, artist_name, plan_data)
            if success:
                return (gr.update(value="✅ 插图方案已保存"), gr.update(visible=True))
            else:
                return (gr.update(value="❌ 插图方案保存失败，请重试"), gr.update(visible=True))
        
        # 审核通过按钮
        approve_btn.click(
            fn=handle_approve,
            inputs=[work_selector],
            outputs=[
                detail_modal,
                detail_title,
                detail_content,
                detail_status_badge,
                detail_timeline,
                review_buttons_row,
                review_result_output,
                illustration_panel,
                illustration_artist,
                illustration_theme,
                illustration_composition,
                illustration_color,
                illustration_light,
                illustration_sd_prompt,
                illustration_negative_prompt,
                draft_action_result,
                draft_html,           # 新增
                review_html,          # 新增
                illustration_html,    # 新增
                layout_html,          # 新增
                published_html,       # 新增
                work_selector,        # 新增
                pending_total,        # 新增
                today_completed       # 新增
            ]
        )

        # 退回修改按钮
        reject_btn.click(
            fn=handle_reject,
            inputs=[work_selector],
            outputs=[
                detail_modal,
                detail_title,
                detail_content,
                detail_status_badge,
                detail_timeline,
                review_buttons_row,
                review_result_output,
                illustration_panel,
                illustration_artist,
                illustration_theme,
                illustration_composition,
                illustration_color,
                illustration_light,
                illustration_sd_prompt,
                illustration_negative_prompt,
                draft_action_result
            ]
        )

        generate_illustration_btn.click(
            fn=handle_generate_illustration,
            inputs=[work_selector, illustration_artist],
            outputs=[
                illustration_theme,
                illustration_composition,
                illustration_color,
                illustration_light,
                illustration_sd_prompt,
                illustration_negative_prompt,
                illustration_result_output,
                illustration_result_output
            ]
        )

        save_illustration_btn.click(
            fn=handle_save_illustration,
            inputs=[
                work_selector,
                illustration_artist,
                illustration_theme,
                illustration_composition,
                illustration_color,
                illustration_light,
                illustration_sd_prompt,
                illustration_negative_prompt
            ],
            outputs=[illustration_result_output, illustration_result_output]
        )
        
        # === 新增：SD插图生成功能 ===
        def handle_generate_image(selected_value, sd_model):
            """生成SD插图"""
            if not selected_value:
                return gr.update(visible=False), "❌ 未选择成果"
            
            if not sd_model:
                return gr.update(visible=False), "❌ 请选择SD模型"
            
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
                return gr.update(visible=False), "❌ 未找到成果"
            
            # 获取已保存的提示词（从illustration_plan中读取）
            illustration_plan = selected_work.get('illustration_plan', {})
            sd_prompt = illustration_plan.get('sd_prompt', '') if illustration_plan else ''
            negative_prompt = illustration_plan.get('negative_prompt', 'low quality,blurry,text,watermark,ugly,extra fingers,deformed,bad anatomy') if illustration_plan else 'low quality,blurry,text,watermark,ugly,extra fingers,deformed,bad anatomy'
            
            print(f"[SD插图生成] work_id={work_id}")
            print(f"[SD插图生成] illustration_plan={illustration_plan}")
            print(f"[SD插图生成] sd_prompt长度={len(sd_prompt)}")
            
            if not sd_prompt:
                return gr.update(visible=False), "❌ 该稿件尚未生成插图方案，请先点击【生成插图设计方案】按钮并保存"
            
            try:
                # 调用SD服务生成图片
                img_path = generate_image(sd_prompt, negative_prompt, sd_model)
                
                # 保存图片路径到 works.json
                # 重新加载最新数据以确保一致性
                works_for_save = load_works_with_status()
                updated = False
                for work in works_for_save:
                    if generate_work_id(work) == work_id:
                        work['image_path'] = img_path
                        updated = True
                        break
                
                if updated:
                    current_dir = os.path.dirname(os.path.abspath(__file__))
                    works_file = os.path.join(current_dir, "..", "data", "works.json")
                    with open(works_file, 'w', encoding='utf-8') as f:
                        json.dump(works_for_save, f, ensure_ascii=False, indent=2)
                    print(f"[SD插图生成] 已更新 works.json: {work_id}")
                
                # 变更状态为 layout
                from ui.workflow_history_manager import change_work_status
                change_work_status(work_id, 'layout')
                
                result_text = f"✅ **插图生成成功**\n\n图片已保存至: {img_path}\n\n状态已更新为：**待排版**"
                
                # 返回更新后的图片预览
                return gr.update(value=img_path, visible=True), result_text
                
            except Exception as e:
                return gr.update(visible=False), str(e)
        
        # 生成插图按钮事件绑定
        generate_image_btn.click(
            fn=handle_generate_image,
            inputs=[work_selector, sd_model_selector],
            outputs=[illustration_preview, illustration_result_output]
        )
        # === SD插图生成功能结束 ===
        
        # === 审核按钮事件处理结束 ===
        
        # === 新增：提交审核和删除按钮事件处理 ===
        def handle_submit_for_review(selected_value):
            """提交审核处理"""
            if not selected_value:
                return (
                    gr.update(visible=False),           # detail_modal
                    "",                                 # detail_title
                    "",                                 # detail_content
                    "",                                 # detail_status_badge
                    "",                                 # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    gr.update(visible=False),          # draft_buttons_row
                    "",                                 # draft_html
                    "",                                 # review_html
                    "",                                 # illustration_html
                    "",                                 # layout_html
                    "",                                 # published_html
                    "",                                 # review_result_output
                    "❌ 未选择成果"                     # draft_action_result
                )
            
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
                return (
                    gr.update(visible=False),           # detail_modal
                    "",                                 # detail_title
                    "",                                 # detail_content
                    "",                                 # detail_status_badge
                    "",                                 # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    gr.update(visible=False),          # draft_buttons_row
                    "",                                 # draft_html
                    "",                                 # review_html
                    "",                                 # illustration_html
                    "",                                 # layout_html
                    "",                                 # published_html
                    "",                                 # review_result_output
                    "❌ 未找到成果"                     # draft_action_result
                )
            
            # 调用提交审核函数
            success = submit_for_review(work_id)
            
            if success:
                result_text = "✅ **提交审核成功**\n\n状态已更新为：**待审核**\n\n请等待副主编审核。"
                
                # 刷新详情页（get_work_detail返回17个值）
                visible, title_md, content_text, badge_html, timeline_html, show_review_buttons, show_submit_button, show_delete_button, review_html, show_illustration_panel, artist_name, illustration_theme, illustration_composition, illustration_color, illustration_light, illustration_sd_prompt, illustration_negative_prompt = get_work_detail(works.index(selected_work))

                # 刷新所有列的卡片布局
                draft_html_new, review_html_new, illustration_html_new, layout_html_new, published_html_new, work_selector_new, pending_total_new, today_completed_new = update_all_columns()

                return (
                    gr.update(visible=True),           # detail_modal
                    title_md,                           # detail_title
                    content_text,                       # detail_content
                    badge_html,                         # detail_status_badge
                    timeline_html,                      # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    gr.update(visible=False),          # draft_buttons_row
                    draft_html_new,                     # draft_html
                    review_html_new,                    # review_html
                    illustration_html_new,              # illustration_html
                    layout_html_new,                    # layout_html
                    published_html_new,                 # published_html
                    review_html,                        # review_result_output
                    result_text                         # draft_action_result
                )
            else:
                return (
                    gr.update(visible=True),           # detail_modal
                    "",                                 # detail_title
                    "",                                 # detail_content
                    "",                                 # detail_status_badge
                    "",                                 # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    gr.update(visible=True),           # draft_buttons_row
                    "",                                 # draft_html
                    "",                                 # review_html
                    "",                                 # illustration_html
                    "",                                 # layout_html
                    "",                                 # published_html
                    "",                                 # review_result_output
                    "❌ 提交审核失败"                   # draft_action_result
                )
        
        def handle_delete_work(selected_value):
            """删除成果处理"""
            if not selected_value:
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), gr.update(visible=False), "", "", "", "", "", "❌ 未选择成果"
            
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
                return gr.update(visible=False), "", "", "", "", gr.update(visible=False), gr.update(visible=False), "", "", "", "", "", "❌ 未找到成果"
            
            # 调用删除函数
            success = delete_work(work_id)
            
            if success:
                result_text = "✅ **删除成功**\n\n该成果已被标记为删除。"
                
                # 刷新所有列的卡片布局
                draft_html_new, review_html_new, illustration_html_new, layout_html_new, published_html_new, work_selector_new, pending_total_new, today_completed_new = update_all_columns()

                return (
                    gr.update(visible=False),           # detail_modal
                    "",                                 # detail_title
                    "",                                 # detail_content
                    "",                                 # detail_status_badge
                    "",                                 # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    gr.update(visible=False),          # draft_buttons_row
                    draft_html_new,                     # draft_html
                    review_html_new,                    # review_html
                    illustration_html_new,              # illustration_html
                    layout_html_new,                    # layout_html
                    published_html_new,                 # published_html
                    "",                                 # review_result_output
                    result_text                         # draft_action_result
                )
            else:
                return (
                    gr.update(visible=True),           # detail_modal
                    "",                                 # detail_title
                    "",                                 # detail_content
                    "",                                 # detail_status_badge
                    "",                                 # detail_timeline
                    gr.update(visible=False),          # review_buttons_row
                    gr.update(visible=True),           # draft_buttons_row
                    "",                                 # draft_html
                    "",                                 # review_html
                    "",                                 # illustration_html
                    "",                                 # layout_html
                    "",                                 # published_html
                    "",                                 # review_result_output
                    "❌ 删除失败"                       # draft_action_result
                )

            # 提交审核按钮
            submit_review_btn.click(
                fn=handle_submit_for_review,
                inputs=[work_selector],
                outputs=[
                    detail_modal,
                    detail_title,
                    detail_content,
                    detail_status_badge,
                    detail_timeline,
                    review_buttons_row,
                    draft_buttons_row,
                    draft_html,
                    review_html,
                    illustration_html,
                    layout_html,
                    published_html,
                    review_result_output,
                    draft_action_result
                ]
            )
        
        # 删除成果按钮
        delete_work_btn.click(
            fn=handle_delete_work,
            inputs=[work_selector],
            outputs=[
                detail_modal,
                detail_title,
                detail_content,
                detail_status_badge,
                detail_timeline,
                review_buttons_row,
                draft_buttons_row,
                draft_html,
                review_html,
                illustration_html,
                layout_html,
                published_html,
                review_result_output,
                draft_action_result
            ]
        )
        # === 提交审核和删除按钮事件处理结束 ===

        # 为每个Tab的HTML组件添加点击事件（通过JavaScript桥接）
        # 注意：由于Gradio限制，这里使用State变量追踪

        # 刷新按钮（手动触发）
        refresh_btn = gr.Button("🔄 刷新成果列表", variant="primary", size="md")
        refresh_btn.click(
            fn=update_all_columns,
            inputs=[],
            outputs=[draft_html, review_html, illustration_html, layout_html, published_html, work_selector, pending_total, today_completed]
        )
        
        # 查看详情按钮（隐藏，保留用于兼容）
        view_detail_btn.click(
            fn=show_work_detail,
            inputs=[work_selector],
            outputs=[
                detail_modal,
                detail_title,
                detail_content,
                detail_status_badge,
                detail_timeline,
                review_buttons_row,
                draft_buttons_row,
                detail_action_result if False else draft_action_result,
                review_result_output,
                illustration_panel,
                illustration_artist,
                illustration_theme,
                illustration_composition,
                illustration_color,
                illustration_light,
                illustration_sd_prompt,
                illustration_negative_prompt
            ]
        )

        # 关闭详情按钮
        close_detail_btn.click(
            fn=lambda: (gr.update(visible=False), None),
            inputs=[],
            outputs=[detail_modal, selected_work_index]
        )
        
        # 自动初始化：在页面创建时立即刷新一次
        # 注意：Gradio不支持在创建时直接设置值，所以我们需要使用load事件
        # 这里我们创建一个隐藏的Button，在页面加载时自动点击
        
        auto_refresh_btn = gr.Button("🔄", visible=False, elem_id="auto_refresh_btn")
        auto_refresh_btn.click(
            fn=update_all_columns,
            inputs=[],
            outputs=[draft_html, review_html, illustration_html, layout_html, published_html, work_selector, pending_total, today_completed]
        )
        
        # 使用JavaScript在页面加载时自动点击刷新按钮
        gr.HTML('''
        <script>
        // 页面加载完成后自动点击刷新按钮
        window.addEventListener('load', function() {
            setTimeout(function() {
                // 方法1: 尝试通过ID查找
                const btn = document.getElementById('auto_refresh_btn');
                if (btn) {
                    btn.click();
                    console.log('[工作中心] 自动刷新完成');
                }
                
                // 方法2: 通过label文本查找SD模型加载按钮（更可靠）
                const allButtons = document.querySelectorAll('button');
                let sdBtnFound = false;
                for (let btn of allButtons) {
                    if (btn.textContent && btn.textContent.includes('加载SD模型')) {
                        btn.click();
                        sdBtnFound = true;
                        console.log('[工作中心] SD模型列表加载完成');
                        break;
                    }
                }
                
                if (!sdBtnFound) {
                    console.warn('[工作中心] 警告: 未找到"加载SD模型"按钮');
                }
            }, 1000);
        });
        </script>
        ''')

        # === 新增：加载SD模型列表的隐藏按钮 ===
        load_sd_models_btn = gr.Button("加载SD模型", visible=False, elem_id="load_sd_models_btn")
        
        def load_sd_models_handler():
            """加载SD模型列表"""
            try:
                print(f"[工作中心] 开始加载SD模型列表...")
                models = get_local_sd_models()
                print(f"[工作中心] 成功加载 {len(models)} 个SD模型: {models}")
                return gr.update(choices=models, value=models[0] if models else None)
            except Exception as e:
                print(f"[工作中心] 加载SD模型失败: {e}")
                import traceback
                traceback.print_exc()
                return gr.update(choices=[], value=None)

        load_sd_models_btn.click(
            fn=load_sd_models_handler,
            inputs=[],
            outputs=[sd_model_selector]
        )
        
        # 绑定可见的刷新按钮
        refresh_sd_models_btn.click(
            fn=load_sd_models_handler,
            inputs=[],
            outputs=[sd_model_selector]
        )
        # === SD模型加载结束 ===
    
    return None  # 返回None，因为Tab已在内部创建
