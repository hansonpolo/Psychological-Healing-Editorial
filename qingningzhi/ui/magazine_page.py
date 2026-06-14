"""
杂志出刊页面模块
支持三套可切换的杂志模板
"""

import gradio as gr


def create_magazine_page():
    """
    创建杂志出刊页面
    
    Returns:
        页面组件元组
    """
    
    with gr.Column():
        gr.Markdown("### 📰 杂志出刊")
        
        # 杂志基本信息
        with gr.Group():
            gr.Markdown("#### 📝 杂志基本信息")
            with gr.Row():
                magazine_name = gr.Textbox(
                    label="刊名",
                    value="心灵之旅",
                    scale=2
                )
                magazine_issue = gr.Textbox(
                    label="刊期",
                    value="2026年第1期",
                    scale=1
                )
            
            magazine_theme = gr.Textbox(
                label="本期主题",
                placeholder="例如：春日疗愈、心灵成长...",
                value=""
            )
            
            magazine_preface = gr.TextArea(
                label="卷首语",
                placeholder="撰写本期杂志的卷首语...",
                lines=5,
                value=""
            )
        
        # 模板选择
        with gr.Group():
            gr.Markdown("#### 🎨 杂志模板")
            with gr.Row():
                template_select = gr.Dropdown(
                    label="选择模板",
                    choices=[
                        ("国风模板", "guofeng"),
                        ("现代简约模板", "modern"),
                        ("文艺杂志模板", "literary")
                    ],
                    value="guofeng",
                    scale=2
                )
                include_images_cb = gr.Checkbox(
                    label="包含插图",
                    value=True,
                    scale=1
                )
            
            template_preview_md = gr.Markdown("""
**国风模板**：米黄色背景，毛笔字体，山水边框，诗歌居中，散文双栏，栏目页带装饰
            """)
        
        # 操作按钮
        with gr.Row():
            collect_btn = gr.Button("📦 收集所有成果", variant="primary")
            generate_preview_btn = gr.Button("👁️ 生成预览", variant="primary")
        
        # 杂志预览
        gr.Markdown("---")
        gr.Markdown("#### 📖 杂志预览")
        preview_html = gr.HTML("", elem_classes=["magazine-preview"])
        
        # 导出按钮
        with gr.Row():
            save_draft_btn = gr.Button("💾 保存草稿", variant="secondary")
            export_pdf_btn = gr.Button("📄 导出为PDF", variant="primary")
        
        gr.Markdown("---")
        gr.Markdown("💡 **提示**：点击「收集所有成果」后，系统会自动按栏目分类整理成果到不同栏目")
    
    return (
        magazine_name,
        magazine_issue,
        magazine_theme,
        magazine_preface,
        template_select,
        include_images_cb,
        collect_btn,
        preview_html,
        generate_preview_btn,
        save_draft_btn,
        export_pdf_btn
    )
