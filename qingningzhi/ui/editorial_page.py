"""
编辑部管理页面模块
包含作家艺术家库和员工管理功能
"""

import gradio as gr


def create_editorial_page(characters, staff_df):
    """
    创建编辑部管理页面
    
    Args:
        characters: 角色列表数据
        staff_df: 员工数据表格
    
    Returns:
        (character_radio, char_detail_display, recruit_btn, fire_btn, 
         role_dropdown, confirm_recruit_btn, staff_table, refresh_btn,
         select_staff_dropdown, new_role_dropdown, adjust_role_btn)
    """
    
    with gr.Tabs():
        # Tab 1: 作家艺术家库
        with gr.TabItem("📚 作家艺术家库"):
            with gr.Row():
                # 左侧：角色选择
                with gr.Column(scale=2):
                    character_radio = gr.Radio(
                        choices=[],
                        label="选择角色",
                        value=None,
                        elem_classes=["character-radio"]
                    )
                    
                    with gr.Row():
                        recruit_btn = gr.Button("🔵 招募", variant="primary", visible=False)
                        fire_btn = gr.Button("❌ 辞退", variant="stop", visible=False)
                
                # 右侧：角色详情
                with gr.Column(scale=3):
                    char_detail_display = gr.Markdown(
                        "👈 请选择一个角色查看详情",
                        elem_classes=["char-detail-box"]
                    )
            
            # 招募岗位选择面板
            with gr.Group(visible=False) as recruit_panel:
                gr.Markdown("### 🎯 选择招募岗位")
                role_dropdown = gr.Dropdown(
                    choices=[
                        "诗词编辑",
                        "散文家",
                        "专栏作家",
                        "心理顾问",
                        "插图师",
                        "副主编"
                    ],
                    label="岗位",
                    value="诗词编辑"
                )
                confirm_recruit_btn = gr.Button("✅ 确认招募", variant="primary")
        
        # Tab 2: 编辑部管理
        with gr.TabItem("👔 编辑部管理"):
            gr.Markdown("### 📋 当前员工列表")
            
            staff_table = gr.Dataframe(
                headers=["姓名", "岗位", "招募时间"],
                datatype=["str", "str", "str"],
                row_count=(0, "dynamic"),
                col_count=(3, "fixed"),
                interactive=False,
                elem_classes=["staff-table"]
            )
            
            with gr.Row():
                refresh_btn = gr.Button("🔄 刷新", variant="secondary")
            
            gr.Markdown("---")
            gr.Markdown("### 🔧 调整岗位")
            
            with gr.Row():
                select_staff_dropdown = gr.Dropdown(
                    choices=[],
                    label="选择员工",
                    allow_custom_value=False
                )
                new_role_dropdown = gr.Dropdown(
                    choices=[
                        "诗词编辑",
                        "散文家",
                        "专栏作家",
                        "心理顾问",
                        "插图师",
                        "副主编"
                    ],
                    label="新岗位",
                    value="诗词编辑"
                )
                adjust_role_btn = gr.Button("调整岗位", variant="primary")
    
    return (
        character_radio,
        char_detail_display,
        recruit_btn,
        fire_btn,
        role_dropdown,
        confirm_recruit_btn,
        staff_table,
        refresh_btn,
        select_staff_dropdown,
        new_role_dropdown,
        adjust_role_btn,
        recruit_panel
    )
