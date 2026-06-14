"""
聊天工作区页面模块
包含左侧垂直员工列表和聊天界面
"""

import gradio as gr


def create_chat_page(staff_list, conversations_state):
    """
    创建聊天工作区页面
    
    Args:
        staff_list: 员工列表数据
        conversations_state: 对话历史状态
    
    Returns:
        (chat_container, selected_char_id, chatbot, msg_input, send_btn, 
         clear_btn, save_work_btn, work_buttons_container, loading_tip)
    """
    
    with gr.Column() as chat_container:
        # 左侧员工列表区域
        with gr.Row():
            # 左侧：垂直员工列表
            with gr.Column(scale=1, min_width=200):
                gr.Markdown("### 👥 已招募员工", elem_classes=["sidebar-title"])
                
                # 员工列表按钮容器
                staff_buttons = []
                for i, staff in enumerate(staff_list):
                    btn_text = f"{staff['name']} {staff['role']}"
                    btn = gr.Button(
                        btn_text,
                        variant="secondary",
                        size="sm",
                        elem_id=f"staff-btn-{i}"
                    )
                    staff_buttons.append(btn)
                
                # 空状态提示
                no_staff_hint = gr.Markdown(
                    "💡 暂无员工，请先在「编辑部」招募",
                    visible=False,
                    elem_classes=["empty-hint"]
                )
            
            # 右侧：聊天区域
            with gr.Column(scale=4):
                # 当前聊天对象信息
                current_char_info = gr.Markdown(
                    "### 💬 选择一个员工开始聊天",
                    elem_classes=["chat-header"]
                )
                
                # 加载提示
                loading_tip = gr.Markdown(
                    "",
                    visible=False,
                    elem_classes=["loading-tip-markdown"]
                )
                
                # 聊天窗口
                chatbot = gr.Chatbot(
                    label="对话记录",
                    height=500,
                    show_copy_button=True,
                    bubble_full_width=False
                )
                
                # 输入区域
                with gr.Row():
                    msg_input = gr.Textbox(
                        placeholder="输入消息...（按Enter发送）",
                        show_label=False,
                        scale=4,
                        container=False
                    )
                    send_btn = gr.Button("📤 发送", variant="primary", scale=1)
                
                # 功能按钮区域
                with gr.Row():
                    clear_btn = gr.Button("🗑️ 清空对话", variant="secondary")
                    save_work_btn = gr.Button("💾 保存当前工作成果", variant="primary")
                
                # 岗位专属按钮容器
                work_buttons_container = gr.HTML("")
        
        # 隐藏的状态变量
        selected_char_id = gr.State(value=None)
    
    return (
        chat_container,
        selected_char_id,
        chatbot,
        msg_input,
        send_btn,
        clear_btn,
        save_work_btn,
        work_buttons_container,
        loading_tip,
        staff_buttons,
        no_staff_hint,
        current_char_info
    )
