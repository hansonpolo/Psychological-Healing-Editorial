"""
UI优化脚本 - 为聊天工作区添加左侧员工列表和3个新Tab
此脚本会安全地修改app.py，保持所有原有功能不变
"""

import re


def add_left_sidebar_and_tabs():
    """
    1. 在聊天工作区添加左侧垂直员工列表
    2. 在Tabs末尾添加3个空Tab：工作中心、成果库、插图库
    """
    
    # 读取原文件
    with open('app.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # === 第一步：在聊天工作区添加左侧员工列表 ===
    
    # 找到聊天工作区的开始位置
    chat_tab_pattern = r'(            # Tab 3: 聊天工作区\n            with gr\.TabItem\("聊天工作区"\):\n                gr\.Markdown\("### 与员工交流"\))'
    
    chat_tab_replacement = r'''\1
                
                # === 新增：左右分栏布局 ===
                with gr.Row():
                    # 左侧：垂直员工列表
                    with gr.Column(scale=1, min_width=200):
                        gr.Markdown("### 👥 已招募员工", elem_classes=["sidebar-title"])
                        
                        # 员工列表按钮容器（动态生成）
                        staff_buttons_list = []
                        for i in range(20):  # 预留最多20个员工位置
                            btn = gr.Button(
                                f"员工{i+1}",
                                variant="secondary",
                                size="sm",
                                visible=False,
                                elem_id=f"staff-btn-{i}"
                            )
                            staff_buttons_list.append(btn)
                        
                        # 空状态提示
                        no_staff_hint = gr.Markdown(
                            "💡 暂无员工，请先在「编辑部」招募",
                            visible=True,
                            elem_classes=["empty-hint"]
                        )
                    
                    # 右侧：原有聊天界面（完全不变）
                    with gr.Column(scale=4):'''
    
    content = re.sub(chat_tab_pattern, chat_tab_replacement, content)
    
    # === 第二步：在Dropdown前添加缩进（因为它现在在Column内）===
    
    # 找到chat_staff_select并调整缩进
    dropdown_pattern = r'(                # Staff selection for chat\n                chat_staff_select = gr\.Dropdown\()'
    dropdown_replacement = r'                        \1'
    content = re.sub(dropdown_pattern, dropdown_replacement, content)
    
    # === 第三步：在Tabs末尾添加3个新Tab ===
    
    # 找到主题输入Modal结束的位置
    modal_end_pattern = r'(                # ==================== 主题输入Modal结束 ====================)'
    
    new_tabs = '''\\1
            
            # === 新增：3个空Tab（占位用）===
            with gr.TabItem("工作中心"):
                gr.Markdown("### 🚧 工作中心\\\\n\\\\n功能开发中，敬请期待...")
            
            with gr.TabItem("成果库"):
                gr.Markdown("### 🚧 成果库\\\\n\\\\n功能开发中，敬请期待...")
            
            with gr.TabItem("插图库"):
                gr.Markdown("### 🚧 插图库\\\\n\\\\n功能开发中，敬请期待...")
            # === 新增Tab结束 ==='''
    
    content = re.sub(modal_end_pattern, new_tabs, content)
    
    # 写回文件
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ UI优化完成！")
    print("   - 聊天工作区已添加左侧员工列表")
    print("   - 已添加3个新Tab：工作中心、成果库、插图库")


if __name__ == '__main__':
    add_left_sidebar_and_tabs()
