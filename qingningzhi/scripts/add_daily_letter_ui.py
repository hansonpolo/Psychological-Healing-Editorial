import os

# 读取原文件
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义今日来信区域代码
daily_letter_ui_code = '''        # 今日来信专属区域
        daily_letter_md = gr.Markdown("")
        
        # 初始化时加载每日来信
        def init_daily_letter():
            letter = generate_daily_letter()
            return f"""### 💌 今日来信

<div style="background: #F5F5DC; border: 2px solid #2F4F4F; border-radius: 8px; padding: 20px; margin: 10px 0;">

{letter}

</div>

---
"""
        
        demo.load(fn=init_daily_letter, inputs=[], outputs=[daily_letter_md])
        
'''

# 找到插入位置（在最新日报摘要之前）
insert_marker = '        # 显示最新日报摘要'

if insert_marker in content:
    new_content = content.replace(insert_marker, daily_letter_ui_code + insert_marker)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("✅ 今日来信UI添加成功！")
else:
    print("❌ 未找到插入位置")
