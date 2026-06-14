"""
添加3个新Tab到app.py - 安全脚本
"""

# 读取原文件
with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 找到插入位置（主题输入Modal结束后）
insert_index = None
for i, line in enumerate(lines):
    if '# ==================== 主题输入Modal结束 ====================' in line:
        insert_index = i + 1
        break

if insert_index:
    # 准备要插入的新Tab代码
    new_tabs = [
        '\n',
        '            # === 新增：3个空Tab（占位用）===\n',
        '            with gr.TabItem("工作中心"):\n',
        '                gr.Markdown("### 🚧 工作中心\\n\\n功能开发中，敬请期待...")\n',
        '            \n',
        '            with gr.TabItem("成果库"):\n',
        '                gr.Markdown("### 🚧 成果库\\n\\n功能开发中，敬请期待...")\n',
        '            \n',
        '            with gr.TabItem("插图库"):\n',
        '                gr.Markdown("### 🚧 插图库\\n\\n功能开发中，敬请期待...")\n',
        '            # === 新增Tab结束 ===\n',
    ]
    
    # 插入新代码
    lines[insert_index:insert_index] = new_tabs
    
    # 写回文件
    with open('app.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print("✅ 已成功添加3个新Tab：工作中心、成果库、插图库")
else:
    print("❌ 未找到插入位置")
