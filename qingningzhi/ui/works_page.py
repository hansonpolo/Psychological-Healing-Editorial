"""
成果库页面模块
展示所有保存的工作成果，支持栏目分类和手动修改
"""

import gradio as gr


def create_works_page():
    """
    创建成果库页面
    
    Returns:
        页面组件元组
    """
    
    with gr.Column():
        gr.Markdown("### 📦 工作成果库")
        gr.Markdown("这里展示所有已保存的工作成果，按时间倒序排列，支持栏目分类管理")
        
        # 分类筛选
        with gr.Row():
            category_filter = gr.Dropdown(
                label="按栏目筛选",
                choices=[
                    ("全部", "all"),
                    ("诗歌", "诗歌"),
                    ("散文", "散文"),
                    ("心理疗愈", "心理疗愈"),
                    ("艺术专栏", "艺术专栏")
                ],
                value="all",
                scale=2
            )
            refresh_btn = gr.Button("🔄 刷新", variant="secondary", scale=1)
        
        # 成果列表表格（增加分类列）
        works_table = gr.Dataframe(
            headers=["序号", "时间", "作者", "岗位", "栏目", "内容摘要"],
            datatype=["number", "str", "str", "str", "str", "str"],
            row_count=(0, "dynamic"),
            col_count=(6, "fixed"),
            interactive=False,
            elem_classes=["works-table"]
        )
        
        # 分类修改区域
        gr.Markdown("---")
        gr.Markdown("#### ✏️ 修改栏目分类")
        
        with gr.Group():
            with gr.Row():
                work_index_input = gr.Number(
                    label="成果序号",
                    precision=0,
                    minimum=0,
                    scale=1
                )
                new_category_select = gr.Dropdown(
                    label="新栏目分类",
                    choices=["诗歌", "散文", "心理疗愈", "艺术专栏"],
                    value="散文",
                    scale=2
                )
                update_category_btn = gr.Button("更新分类", variant="primary", scale=1)
        
        category_status_md = gr.Markdown("")
        
        with gr.Row():
            export_all_btn = gr.Button("📥 导出全部成果", variant="primary")
        
        gr.Markdown("---")
        gr.Markdown("💡 **提示**：在「工作中心」与员工聊天后，点击「💾 保存当前工作成果」即可添加新成果。新成果会自动分类，也可在此手动调整。")
    
    return (
        works_table,
        category_filter,
        refresh_btn,
        work_index_input,
        new_category_select,
        update_category_btn,
        category_status_md,
        export_all_btn
    )
