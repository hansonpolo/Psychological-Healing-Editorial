import os

# 读取原文件
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义今日来信UI代码
daily_letter_ui_code = '''        
        # 今日来信显示区域
        daily_letter_md = gr.Markdown("")
        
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

# 找到插入位置（在gr.Markdown("## 欢迎回来，主编")之后）
insert_marker = '        gr.Markdown("## 欢迎回来，主编")'

if insert_marker in content:
    new_content = content.replace(insert_marker, insert_marker + daily_letter_ui_code)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("✅ 今日来信UI添加成功！")
else:
    print("❌ 未找到插入位置")
