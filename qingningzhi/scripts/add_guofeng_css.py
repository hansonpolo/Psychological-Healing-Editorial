import os

# 读取原文件
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义CSS样式
css_code = '''    # 国风治愈风格 - 全局CSS样式
    guofeng_css = """
    body, .gradio-container { font-family: KaiTi, STKaiti, serif !important; background: linear-gradient(135deg, #F5F5DC 0%, #E8E4D9 50%, #F5F5DC 100%) !important; }
    h1 { color: #2F4F4F !important; font-weight: bold !important; text-align: center !important; border-bottom: 3px solid #8B0000 !important; padding-bottom: 15px !important; }
    h2 { color: #2F4F4F !important; font-weight: bold !important; border-left: 5px solid #8B0000 !important; padding-left: 15px !important; }
    h3 { color: #2F4F4F !important; font-weight: bold !important; }
    .tab-nav button { font-family: KaiTi, STKaiti, serif !important; color: #2F4F4F !important; border: 2px solid #2F4F4F !important; border-radius: 6px !important; margin: 5px !important; transition: all 0.3s ease !important; }
    .tab-nav button.selected { background: #2F4F4F !important; color: white !important; border-color: #8B0000 !important; }
    .tab-nav button:hover { background: rgba(47, 79, 79, 0.1) !important; transform: translateY(-2px) !important; }
    .block, .gr-box, .gr-form { background: #F5F5DC !important; border: 1px solid #2F4F4F !important; border-radius: 8px !important; box-shadow: 0 2px 8px rgba(47, 79, 79, 0.15) !important; padding: 15px !important; margin: 10px 0 !important; }
    button.primary, .gr-button-primary { background: #2F4F4F !important; color: white !important; border: none !important; border-radius: 6px !important; font-family: KaiTi, STKaiti, serif !important; font-weight: bold !important; transition: all 0.3s ease !important; }
    button.primary:hover, .gr-button-primary:hover { background: #1a3333 !important; transform: translateY(-2px) !important; box-shadow: 0 4px 12px rgba(47, 79, 79, 0.3) !important; }
    button.secondary, .gr-button-secondary { background: white !important; color: #2F4F4F !important; border: 2px solid #2F4F4F !important; border-radius: 6px !important; font-family: KaiTi, STKaiti, serif !important; transition: all 0.3s ease !important; }
    button.secondary:hover, .gr-button-secondary:hover { background: rgba(47, 79, 79, 0.1) !important; transform: translateY(-2px) !important; }
    input, textarea, .gr-textbox, .gr-input { background: white !important; border: 2px solid #2F4F4F !important; border-radius: 6px !important; font-family: KaiTi, STKaiti, serif !important; color: #2F4F4F !important; }
    input:focus, textarea:focus, .gr-textbox:focus { border-color: #8B0000 !important; box-shadow: 0 0 8px rgba(139, 0, 0, 0.2) !important; }
    select, .gr-dropdown { background: white !important; border: 2px solid #2F4F4F !important; border-radius: 6px !important; font-family: KaiTi, STKaiti, serif !important; color: #2F4F4F !important; }
    table, .gr-dataframe { background: white !important; border: 1px solid #2F4F4F !important; border-radius: 8px !important; overflow: hidden !important; }
    table th, .gr-dataframe th { background: #2F4F4F !important; color: white !important; font-family: KaiTi, STKaiti, serif !important; font-weight: bold !important; }
    table td, .gr-dataframe td { font-family: KaiTi, STKaiti, serif !important; color: #2F4F4F !important; }
    .gr-markdown { font-family: KaiTi, STKaiti, serif !important; color: #2F4F4F !important; background: rgba(245, 245, 220, 0.5) !important; padding: 15px !important; border-radius: 8px !important; border-left: 4px solid #8B0000 !important; }
    ::-webkit-scrollbar { width: 8px !important; height: 8px !important; }
    ::-webkit-scrollbar-track { background: #F5F5DC !important; border-radius: 4px !important; }
    ::-webkit-scrollbar-thumb { background: #2F4F4F !important; border-radius: 4px !important; }
    ::-webkit-scrollbar-thumb:hover { background: #8B0000 !important; }
    """

'''

# 替换目标代码
old_code = '''def create_app():
    characters = load_characters()

    with gr.Blocks(title="心理疗愈编辑部") as demo:'''

new_code = '''def create_app():
    characters = load_characters()

''' + css_code + '''    with gr.Blocks(title="心理疗愈编辑部", css=guofeng_css) as demo:'''

# 执行替换
if old_code in content:
    new_content = content.replace(old_code, new_code)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("✅ CSS样式添加成功！")
else:
    print("❌ 未找到目标代码，替换失败")
