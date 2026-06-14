import os
import json
import gradio as gr
from datetime import datetime
import requests
import random  # 新增：用于作品参考功能的随机抽取

# ==================== 新增：架构整理导入 ====================
from core.prompt_templates import (
    DAILY_LETTER_GREETINGS,
    WORK_BUTTON_PROMPTS,
    build_system_prompt,
    get_theme_prompt
)
from core.magazine_generator import generate_full_magazine_html
from core.workflow_utils import (
    load_workflow_meta,
    save_workflow_meta,
    update_work_status,
    record_work_session
)
from services.ollama_service import call_ollama
from services.storage_service import read_json, write_json, ensure_dir
from services.category_service import (
    CATEGORIES,
    classify_work,
    ensure_categories,
    save_work_category,
    categorize_works_by_category
)
from core.magazine_templates import (
    MAGAZINE_TEMPLATES,
    generate_magazine_html,
    generate_full_magazine_html
)
# ==================== 架构整理导入结束 ====================

# ==================== UI模块导入 ====================
from ui.chat_page import create_chat_page
from ui.editorial_page import create_editorial_page
from ui.home_page import create_home_page
from ui.works_page import create_works_page
from ui.illustrations_page import create_illustrations_page
from ui.magazine_page import create_magazine_page
# ==================== UI模块导入结束 ====================
# ==================== 架构整理导入结束 ====================

# 【重要】项目根目录是 app.py 的上级目录（orange/）
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))

# 角色配置文件路径（style.json等）
CHARACTER_DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "character_data")

# 作品文件路径（works.txt）- 在项目根目录下
WORKS_DATA_DIR = os.path.join(PROJECT_ROOT, "character_data")

STAFF_FILE = os.path.join(os.path.dirname(__file__), "data", "staff.json")
CONVERSATION_DIR = os.path.join(os.path.dirname(__file__), "data", "conversations")


def load_characters():
    chars = []
    if not os.path.exists(CHARACTER_DATA_DIR):
        return chars
    for name in sorted(os.listdir(CHARACTER_DATA_DIR)):
        path = os.path.join(CHARACTER_DATA_DIR, name, "style.json")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    chars.append(json.load(f))
            except Exception:
                continue
    return chars


def save_character(ch):
    cid = ch.get("id")
    if not cid:
        return False
    folder = os.path.join(CHARACTER_DATA_DIR, cid)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "style.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ch, f, ensure_ascii=False, indent=2)
    return True


def load_staff():
    if not os.path.exists(os.path.dirname(STAFF_FILE)):
        os.makedirs(os.path.dirname(STAFF_FILE), exist_ok=True)
    if not os.path.exists(STAFF_FILE):
        return {}
    try:
        with open(STAFF_FILE, "r", encoding="utf-8") as f:
            lst = json.load(f)
            return {item['id']: item for item in lst}
    except Exception:
        return {}


def save_staff(staff_dict):
    lst = list(staff_dict.values())
    with open(STAFF_FILE, "w", encoding="utf-8") as f:
        json.dump(lst, f, ensure_ascii=False, indent=2)


ROLES = [
    "诗词编辑",
    "散文家",
    "专栏作家",
    "心理顾问",
    "插图师",
    "副主编",
]


def make_markdown_detail(ch):
    md = f"# {ch.get('name','')}\n\n**部门**: {ch.get('department','')}\n\n**标签**: {', '.join(ch.get('tags',[]))}\n\n---\n\n**生平简介**\n{ch.get('bio','')}\n\n**性格特点**\n{ch.get('personality','')}\n\n**写作风格**\n{ch.get('writing_style','')}\n"
    return md


def create_app():
    characters = load_characters()

    # 国风治愈风格 - 全局CSS样式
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
    
    /* Radio组件样式 - 确保显示为圆形单选按钮，并有清晰的选中反馈 */
    /* 使用自定义类名和多种选择器确保兼容性 */
    .custom-radio, .custom-radio label, 
    .gr-radio, .gr-Radio, [data-testid="radio"], 
    input[type="radio"] { 
        cursor: pointer !important; 
        transition: all 0.3s ease !important; 
    }
    .custom-radio input[type="radio"],
    input[type="radio"] {
        appearance: radio !important;
        -webkit-appearance: radio !important;
        -moz-appearance: radio !important;
        width: 18px !important;
        height: 18px !important;
        margin-right: 8px !important;
        accent-color: #2F4F4F !important;
        border-radius: 50% !important;
        border: 2px solid #2F4F4F !important;
    }
    .custom-radio input[type="radio"]:checked,
    input[type="radio"]:checked {
        accent-color: #8B0000 !important;
        background-color: #8B0000 !important;
        border-color: #8B0000 !important;
        transform: scale(1.1) !important;
        box-shadow: 0 0 8px rgba(139, 0, 0, 0.3) !important;
    }
    .custom-radio label:hover, .gr-radio label:hover, .gr-Radio label:hover {
        background: rgba(47, 79, 79, 0.1) !important;
        border-radius: 4px !important;
        padding: 4px 8px !important;
    }
    

    ::-webkit-scrollbar { width: 8px !important; height: 8px !important; }
    ::-webkit-scrollbar-track { background: #F5F5DC !important; border-radius: 4px !important; }
    ::-webkit-scrollbar-thumb { background: #2F4F4F !important; border-radius: 4px !important; }
    ::-webkit-scrollbar-thumb:hover { background: #8B0000 !important; }
    """

    with gr.Blocks(title="心理疗愈编辑部", css=guofeng_css) as demo:
        gr.Markdown("# 《心理疗愈编辑部》")
        gr.Markdown("## 欢迎回来，主编")        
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



        # ==================== 新增：每日来信功能 ====================
        LETTERS_FILE = os.path.join(os.path.dirname(__file__), "data", "letters.json")
        
        def generate_daily_letter():
            """生成每日来信"""
            try:
                staff = load_staff()
                
                if not staff:
                    return "暂无已招募的员工，请先在作家艺术家库中招募员工。"
                
                char_id = random.choice(list(staff.keys()))
                employee = staff[char_id]
                name = employee.get('name', '未知')
                role = employee.get('role', '未分配')
                
                characters = load_characters()
                char_info = None
                for ch in characters:
                    if ch.get('id') == char_id:
                        char_info = ch
                        break
                
                if not char_info:
                    return f"{name}（{role}）：主编您好，今日工作顺利，愿您心情愉快！"
                
                personality = char_info.get('personality', '')
                writing_style = char_info.get('writing_style', '')
                
                greetings = {
                    'poetic': [
                        f"主编安好，愿文字如春风，温暖每一颗心灵。——{name}",
                        f"晨起执笔，暮归读书，愿编辑部日日安宁。——{name}",
                        f"文字是心灵的桥梁，感谢您搭建这座桥。——{name}",
                        f"一纸墨香，半卷清风，愿主编心境澄明。——{name}",
                    ],
                    'philosophical': [
                        f"主编，人生如逆旅，我亦是行人，愿您从容前行。——{name}",
                        f"世间万物皆有裂痕，那是光照进来的地方。——{name}",
                        f"心若向阳，无畏悲伤；心若向暖，安之若素。——{name}",
                        f"真正的平静，不是避开车马喧嚣，而是在心中修篱种菊。——{name}",
                    ],
                    'warm': [
                        f"主编早安，愿今天的阳光和您一样温暖。——{name}",
                        f"工作再忙，也别忘了给自己泡杯热茶哦。——{name}",
                        f"感谢您的付出，让这个世界多了一份温柔。——{name}",
                        f"每一天都是新的开始，祝您今天充满力量。——{name}",
                    ],
                    'encouraging': [
                        f"主编加油！您的努力正在改变很多人的生活。——{name}",
                        f"坚持就是胜利，我们一起向前走吧！——{name}",
                        f"相信自己的力量，您比想象中更强大。——{name}",
                        f"每一次编辑都是对世界的温柔回应，继续吧！——{name}",
                    ]
                }
                
                style_lower = writing_style.lower()
                if any(word in style_lower for word in ['诗', '浪漫', '意境', '抒情']):
                    greeting_type = 'poetic'
                elif any(word in style_lower for word in ['哲', '思辨', '深刻', '思考']):
                    greeting_type = 'philosophical'
                elif any(word in style_lower for word in ['温暖', '治愈', '温馨', '柔和']):
                    greeting_type = 'warm'
                else:
                    greeting_type = 'encouraging'
                
                letter_content = random.choice(greetings[greeting_type])
                
                save_letter_history(char_id, name, role, letter_content)
                
                return letter_content
                
            except Exception as e:
                print(f"[生成来信] 错误: {e}")
                return "主编您好，祝您工作顺利，心情愉快！"
        
        def save_letter_history(char_id, name, role, content):
            """保存来信历史"""
            try:
                letters_dir = os.path.dirname(LETTERS_FILE)
                if not os.path.exists(letters_dir):
                    os.makedirs(letters_dir, exist_ok=True)
                
                letters_list = []
                if os.path.exists(LETTERS_FILE):
                    with open(LETTERS_FILE, 'r', encoding='utf-8') as f:
                        letters_list = json.load(f)
                
                letter_record = {
                    "char_id": char_id,
                    "name": name,
                    "role": role,
                    "content": content,
                    "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "date": datetime.now().strftime('%Y年%m月%d日')
                }
                letters_list.append(letter_record)
                
                if len(letters_list) > 50:
                    letters_list = letters_list[-50:]
                
                with open(LETTERS_FILE, 'w', encoding='utf-8') as f:
                    json.dump(letters_list, f, ensure_ascii=False, indent=2)
                
            except Exception as e:
                print(f"[保存来信历史] 错误: {e}")
        # ==================== 每日来信功能结束 ====================

        # State variables
        selected_char_id = gr.State(None)
        work_theme = gr.State("")  # 【新增】存储工作主题
        
        with gr.Tabs():
            # Tab 1: 作家艺术家库
            with gr.TabItem("作家艺术家库"):
                gr.Markdown("### 选择作家/艺术家")
                
                # Character selection using Radio
                char_selector = gr.Radio(
                    label="作家艺术家列表",
                    choices=[],
                    interactive=True,
                    elem_classes=["custom-radio"]
                )
                
                with gr.Row():
                    view_detail_btn = gr.Button("📖 查看详情", size="sm")
                    recruit_action_btn = gr.Button("🔵 招募", variant="primary", size="sm", visible=False)
                    fire_action_btn = gr.Button("❌ 辞退", variant="stop", size="sm", visible=False)
                        
                    with gr.Column(scale=2):
                        details_md = gr.Markdown("请选择左侧卡片查看详情。")

                # Recruitment panel (initially hidden)
                with gr.Column(visible=False) as recruit_panel:
                    gr.Markdown("### 🔵 招募员工")
                    recruit_char_name = gr.Markdown("")
                    role_dropdown = gr.Dropdown(
                        choices=ROLES,
                        label="选择岗位",
                        value=None,
                        interactive=True
                    )
                    with gr.Row():
                        confirm_recruit_btn = gr.Button("确认招募", variant="primary")
                        cancel_recruit_btn = gr.Button("取消")
                
                recruit_message = gr.Textbox(visible=False)

            # Tab 2: 编辑部管理
            with gr.TabItem("编辑部管理"):
                gr.Markdown("### 当前员工列表")
                
                staff_table = gr.Dataframe(
                    headers=["姓名", "岗位", "招募时间"],
                    datatype=["str", "str", "str"],
                    row_count=(10, "dynamic"),
                    column_count=3,
                    interactive=False
                )
                
                refresh_btn = gr.Button("🔄 刷新员工列表", variant="secondary")
                
                gr.Markdown("### 调整员工岗位")
                with gr.Row():
                    staff_select = gr.Dropdown(
                        label="选择员工",
                        choices=[],
                        interactive=True
                    )
                    new_role_select = gr.Dropdown(
                        label="新岗位",
                        choices=ROLES,
                        interactive=True
                    )
                    adjust_btn = gr.Button("调整岗位", variant="primary")
                
                adjust_result = gr.Markdown("")

            # Tab 3: 聊天工作区
            with gr.TabItem("聊天工作区"):
                gr.Markdown("### 与员工交流")
                
                # Staff selection for chat
                chat_staff_select = gr.Dropdown(
                    label="选择要聊天的员工",
                    choices=[],
                    interactive=True
                )
                
                # Chat container (initially hidden)
                with gr.Column(visible=False) as chat_container:
                    # Chat header with avatar and info
                    chat_header = gr.HTML("")
                    
                    # Chat history display
                    chat_history_html = gr.HTML("")
                    
                    # Loading indicator
                    loading_indicator = gr.Markdown("", visible=False)
                    
                    # ==================== 新增：岗位专属工作按钮 ====================
                    work_buttons_container = gr.Column(visible=False)
                    with work_buttons_container:
                        gr.Markdown("### 💼 岗位专属工作")
                        
                        # 诗词编辑按钮
                        with gr.Row(visible=False) as poet_buttons:
                            create_poem_btn = gr.Button("📝 创作疗愈诗词", variant="secondary", size="sm")
                            custom_poem_btn = gr.Button("✍️ 写一首关于[主题]的诗", variant="secondary", size="sm")
                        
                        # 散文家按钮
                        with gr.Row(visible=False) as essayist_buttons:
                            create_essay_btn = gr.Button("📖 写一篇疗愈散文", variant="secondary", size="sm")
                            custom_essay_btn = gr.Button("📝 写一篇关于[主题]的随笔", variant="secondary", size="sm")
                        
                        # 插图师按钮
                        with gr.Row(visible=False) as illustrator_buttons:
                            design_illustration_btn = gr.Button("🎨 设计插图方案", variant="secondary", size="sm")
                            custom_illustration_btn = gr.Button("🖼️ 为[主题]设计插图", variant="secondary", size="sm")
                        
                        # 副主编按钮
                        with gr.Row(visible=False) as deputy_editor_buttons:
                            generate_daily_report_btn = gr.Button("📊 生成今日日报", variant="secondary", size="sm")
                            collect_results_btn = gr.Button("📦 收集所有成果", variant="secondary", size="sm")
                        
                        # 其他岗位通用按钮
                        with gr.Row(visible=False) as general_work_btn_row:
                            start_work_btn = gr.Button("💼 开始工作", variant="primary", size="md")
                    # ==================== 岗位专属工作按钮结束 ====================
                    
                    # ==================== 新增：成果保存和导出按钮 ====================
                    with gr.Row() as work_action_buttons:
                        save_work_btn = gr.Button("💾 保存当前工作成果", variant="primary", size="md")
                        export_work_btn = gr.Button("📥 导出为文本", variant="secondary", size="md")
                    
                    work_action_result = gr.Markdown("", visible=True)
                    # ==================== 成果保存和导出按钮结束 ====================
                    
                    # Input area
                    with gr.Row():
                        chat_input = gr.Textbox(
                            label="输入消息",
                            placeholder="输入你想说的话...",
                            lines=3,
                            interactive=True
                        )
                    
                    with gr.Row():
                        send_btn = gr.Button("发送", variant="primary", size="lg")
                        clear_chat_btn = gr.Button("清空对话", variant="secondary", size="lg")

                # ==================== 新增：主题输入Modal ====================
                with gr.Column(visible=False) as theme_modal:
                    gr.Markdown("### 📝 请输入主题")
                    theme_input = gr.Textbox(
                        label="主题内容",
                        placeholder="例如：春天的希望、夜晚的宁静...",
                        lines=2,
                        interactive=True
                    )
                    with gr.Row():
                        confirm_theme_btn = gr.Button("确认", variant="primary")
                        cancel_theme_btn = gr.Button("取消")
                    
                    theme_work_type = gr.State("")  # 存储要执行的工作类型
                # ==================== 主题输入Modal结束 ====================

            # === 新增：工作中心页面（从独立模块导入）===
            from ui.workflow_page import create_workflow_page
            create_workflow_page()
            
            with gr.TabItem("成果库"):
                (works_table,
                 category_filter,
                 works_refresh_btn,
                 work_index_input,
                 new_category_select,
                 update_category_btn,
                 category_status_md,
                 export_all_btn) = create_works_page()
            
            with gr.TabItem("插图库"):
                from ui.illustration_library import create_illustration_library_page
                (ill_gallery,
                 ill_illustrations_state,
                 ill_refresh_btn,
                 ill_selected_image,
                 ill_selected_title,
                 ill_selected_illustrator,
                 ill_selected_time,
                 ill_status_md) = create_illustration_library_page()
            # === 新增Tab结束 ===

            # Tab 4: 杂志出刊
            with gr.TabItem("杂志出刊"):
                gr.Markdown("### 📖 杂志出刊管理")
                
                # 杂志基本信息
                with gr.Row():
                    with gr.Column(scale=1):
                        magazine_name = gr.Textbox(
                            label="刊名",
                            value="心灵之旅",
                            interactive=True
                        )
                    with gr.Column(scale=1):
                        magazine_issue = gr.Textbox(
                            label="刊期",
                            value="2026年第1期",
                            interactive=True
                        )
                
                magazine_theme = gr.Textbox(
                    label="本期主题",
                    placeholder="例如：春天的希望、心灵疗愈...",
                    interactive=True
                )
                
                preface_text = gr.Textbox(
                    label="卷首语",
                    placeholder="请输入卷首语内容...",
                    lines=5,
                    interactive=True
                )
                
                # 模板选择
                with gr.Group():
                    gr.Markdown("#### 🎨 杂志模板")
                    with gr.Row():
                        magazine_template = gr.Dropdown(
                            label="选择模板",
                            choices=[
                                ("国风模板", "guofeng"),
                                ("现代简约模板", "modern"),
                                ("文艺杂志模板", "literary")
                            ],
                            value="guofeng",
                            scale=2
                        )
                        magazine_include_images = gr.Checkbox(
                            label="包含插图",
                            value=True,
                            scale=1
                        )
                    
                    template_desc = gr.Markdown("**国风模板**：米黄色背景，毛笔字体，山水边框，诗歌居中，散文双栏，栏目页带装饰")
                
                with gr.Row():
                    collect_all_btn = gr.Button("📦 收集所有成果", variant="primary", size="lg")
                    preview_btn = gr.Button("👁️ 生成预览", variant="secondary", size="lg")
                    save_draft_btn = gr.Button("💾 保存草稿", variant="secondary", size="lg")
                    export_pdf_btn = gr.Button("📄 导出为PDF", variant="secondary", size="lg")
                
                magazine_status = gr.Markdown("", visible=False)
                
                # 杂志预览区域
                gr.Markdown("### 杂志预览")
                magazine_preview_html = gr.HTML("<div style='text-align: center; color: #999; padding: 40px;'>点击'生成预览'查看杂志</div>")

        # ==================== 新增：作品参考功能 ====================
        def load_character_works(char_id):
            """
            【新增功能】从 character_data/{char_id}/works.txt 读取作品文本
            路径规则：使用 WORKS_DATA_DIR（指向 orange/character_data/）
            返回：段落列表，如果文件不存在或读取失败则返回空列表（不创建文件）
            """
            works_file = os.path.join(WORKS_DATA_DIR, char_id, "works.txt")
            
            try:
                # 检查文件是否存在，不存在直接返回空列表（不创建）
                if not os.path.exists(works_file):
                    return []
                
                # 读取UTF-8编码的文本文件
                with open(works_file, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                
                # 如果文件为空，返回空列表
                if not content:
                    return []
                
                # 按单个空行分割段落（\n\n 表示段落分隔）
                paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
                
                # 如果没有找到双换行分隔，尝试按单换行分割
                if len(paragraphs) <= 1:
                    paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
                
                return paragraphs
            
            except Exception as e:
                # 异常处理：读取失败时打印错误信息，返回空列表，程序不崩溃
                print(f"[作品参考] 读取失败 {char_id}: {e}")
                return []

        def get_random_work_segment(char_id):
            """
            【新增功能】从角色作品中随机抽取一个段落
            返回：随机段落的文本字符串，如果没有作品则返回空字符串
            """
            paragraphs = load_character_works(char_id)
            
            # 如果没有段落，返回空字符串
            if not paragraphs:
                return ""
            
            # 随机选择一个段落
            selected = random.choice(paragraphs)
            return selected
        # ==================== 作品参考功能结束 ====================

        # Helper functions for chat
        def update_char_selector():
            """Update character selector with recruitment status"""
            staff = load_staff()
            choices = []
            
            for ch in characters:
                cid = ch['id']
                is_recruited = cid in staff
                status = "✅ 已招募" if is_recruited else "❌ 未招募"
                choices.append((f"{ch['name']} ({ch['department']}) - {status}", cid))
            
            return gr.update(choices=choices)

        def on_char_select(char_id):
            """Handle character selection"""
            if not char_id:
                return gr.update(visible=False), gr.update(visible=False), "请选择一个角色", None
            
            staff = load_staff()
            is_recruited = char_id in staff
            
            # Update button visibility
            recruit_vis = not is_recruited
            fire_vis = is_recruited
            
            # Show details
            for ch in characters:
                if ch['id'] == char_id:
                    return gr.update(visible=recruit_vis), gr.update(visible=fire_vis), make_markdown_detail(ch), char_id
            
            return gr.update(visible=False), gr.update(visible=False), "未找到该角色", None

        def handle_recruit_click(char_id):
            """Handle recruit button click"""
            # Find character name
            char_name = ""
            for ch in characters:
                if ch['id'] == char_id:
                    char_name = ch['name']
                    break
            
            return gr.update(visible=True), char_id, f"### 招募 {char_name}"

        def handle_fire_click(char_id):
            """Handle fire button click"""
            staff = load_staff()
            if char_id in staff:
                removed_name = staff[char_id]['name']
                del staff[char_id]
                save_staff(staff)
                # Refresh all related UI components
                return (
                    update_char_selector(),           # 1. 刷新角色选择器
                    gr.update(visible=False),         # 2. 隐藏招募面板
                    gr.update(visible=False),         # 3. 隐藏辞退按钮
                    f"已辞退 {removed_name}，该员工已回归作家库",  # 4. 提示消息
                    "请选择左侧卡片查看详情。",        # 5. 清空角色详情
                    load_staff_table(),               # 6. 刷新员工表格
                    update_staff_choices()            # 7. 刷新聊天员工选择器
                )
            return (
                update_char_selector(),
                gr.update(visible=False),
                gr.update(visible=False),
                "该员工不存在",
                "请选择左侧卡片查看详情。",
                load_staff_table(),
                update_staff_choices()
            )

        def close_recruit_modal():
            """Close recruitment modal"""
            return gr.update(visible=False), None, ""

        def confirm_recruitment(char_id, role):
            """Confirm recruitment"""
            if not char_id or not role:
                return gr.update(visible=True), char_id, "", "请先选择岗位！"
            
            # Find character name
            char_name = ""
            for ch in characters:
                if ch['id'] == char_id:
                    char_name = ch['name']
                    break
            
            staff = load_staff()
            staff[char_id] = {
                'id': char_id,
                'name': char_name,
                'role': role,
                'recruited_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            save_staff(staff)
            
            return gr.update(visible=False), None, "", f"成功招募 {char_name} 为 {role}"

        def load_conversation(char_id):
            """Load conversation history for a character"""
            if not os.path.exists(CONVERSATION_DIR):
                os.makedirs(CONVERSATION_DIR, exist_ok=True)
            path = os.path.join(CONVERSATION_DIR, f"{char_id}.json")
            if not os.path.exists(path):
                return []
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []

        def save_conversation(char_id, messages):
            """Save conversation history for a character"""
            if not os.path.exists(CONVERSATION_DIR):
                os.makedirs(CONVERSATION_DIR, exist_ok=True)
            path = os.path.join(CONVERSATION_DIR, f"{char_id}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=2)

        # ==================== 新增：成果保存和导出功能 ====================
        WORKS_FILE = os.path.join(os.path.dirname(__file__), "data", "works.json")
        DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "downloads")
        
        def save_current_work(char_id):
            """
            【保存当前工作成果】
            - 读取当前角色、最后一条AI回复、当前时间
            - 累加追加到 data/works.json（不覆盖）
            - 返回成功/失败提示
            """
            try:
                # 检查员工是否存在
                staff = load_staff()
                if char_id not in staff:
                    return "❌ 保存失败：该员工不存在"
                
                # 查找角色详情
                character = None
                for ch in characters:
                    if ch['id'] == char_id:
                        character = ch
                        break
                
                if not character:
                    return "❌ 保存失败：找不到角色信息"
                
                # 加载对话历史，获取最后一条AI回复
                messages = load_conversation(char_id)
                if not messages:
                    return "❌ 保存失败：暂无对话记录"
                
                # 找到最后一条AI回复
                last_ai_msg = None
                for msg in reversed(messages):
                    if msg['role'] == 'assistant':
                        last_ai_msg = msg
                        break
                
                if not last_ai_msg:
                    return "❌ 保存失败：暂无AI回复"
                
                # 构建成果数据
                work_data = {
                    'char_id': char_id,
                    'char_name': character['name'],
                    'role': staff[char_id]['role'],
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'content': last_ai_msg['content']
                }
                
                # 确保data目录存在（只创建data目录，不创建其他多余文件夹）
                data_dir = os.path.dirname(WORKS_FILE)
                if not os.path.exists(data_dir):
                    os.makedirs(data_dir, exist_ok=True)
                
                # 读取现有成果（如果文件存在）
                works_list = []
                if os.path.exists(WORKS_FILE):
                    try:
                        with open(WORKS_FILE, 'r', encoding='utf-8') as f:
                            works_list = json.load(f)
                        if not isinstance(works_list, list):
                            works_list = []
                    except Exception:
                        works_list = []
                
                # 累加追加新成果
                works_list.append(work_data)
                
                # 保存到文件
                with open(WORKS_FILE, 'w', encoding='utf-8') as f:
                    json.dump(works_list, f, ensure_ascii=False, indent=2)
                
                return "✅ 成果已永久保存"
                
            except Exception as e:
                print(f"[保存成果] 错误: {e}")
                return f"❌ 保存失败：{str(e)}"

        def export_current_work(char_id):
            """
            【导出为文本】
            - 将最后一条AI回复导出为.txt文件
            - 输出到根目录downloads文件夹
            - 返回成功/失败提示
            """
            try:
                # 检查员工是否存在
                staff = load_staff()
                if char_id not in staff:
                    return "❌ 导出失败：该员工不存在"
                
                # 查找角色详情
                character = None
                for ch in characters:
                    if ch['id'] == char_id:
                        character = ch
                        break
                
                if not character:
                    return "❌ 导出失败：找不到角色信息"
                
                # 加载对话历史，获取最后一条AI回复
                messages = load_conversation(char_id)
                if not messages:
                    return "❌ 导出失败：暂无对话记录"
                
                # 找到最后一条AI回复
                last_ai_msg = None
                for msg in reversed(messages):
                    if msg['role'] == 'assistant':
                        last_ai_msg = msg
                        break
                
                if not last_ai_msg:
                    return "❌ 导出失败：暂无AI回复"
                
                # 生成文本内容
                txt_content = f"""工作成果
{'='*60}

员工姓名：{character['name']}
岗位：{staff[char_id]['role']}
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'-'*60}
成果内容：
{'-'*60}

{last_ai_msg['content']}

{'='*60}
"""
                
                # 确保downloads目录存在
                if not os.path.exists(DOWNLOADS_DIR):
                    os.makedirs(DOWNLOADS_DIR, exist_ok=True)
                
                # 生成文件名
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{char_id}_{timestamp}.txt"
                filepath = os.path.join(DOWNLOADS_DIR, filename)
                
                # 保存文件
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(txt_content)
                
                return f"✅ 导出成功：{filename}"
                
            except Exception as e:
                print(f"[导出成果] 错误: {e}")
                return gr.update(value=f"❌ 导出失败：{str(e)}", visible=True)

        # ==================== 成果库页面功能 ====================
        
        def load_works_table(category_filter="all"):
            """
            加载成果列表到表格
            - 自动为旧数据添加分类字段
            - 支持按栏目筛选
            """
            try:
                works = ensure_categories(WORKS_FILE)
                
                # 按时间倒序排列
                works_sorted = sorted(works, key=lambda w: w.get('timestamp', ''), reverse=True)
                
                # 筛选分类
                if category_filter != "all":
                    works_sorted = [w for w in works_sorted if w.get('category', '') == category_filter]
                
                # 构建表格数据
                table_data = []
                for idx, work in enumerate(works_sorted):
                    content = work.get('content', '')
                    # 提取标题或摘要
                    title = ""
                    for line in content.split('\n'):
                        line = line.strip()
                        if line.startswith('#'):
                            title = line.lstrip('#').strip()
                            break
                    if not title:
                        title = content[:30] + "..." if len(content) > 30 else content
                    
                    table_data.append([
                        idx,  # 序号
                        work.get('timestamp', ''),
                        work.get('char_name', ''),
                        work.get('role', ''),
                        work.get('category', '散文'),
                        title
                    ])
                
                return table_data
                
            except Exception as e:
                print(f"[成果库] 加载失败: {e}")
                return []
        
        def on_category_filter_change(category):
            """分类筛选变化时重新加载表格"""
            return load_works_table(category)
        
        def on_update_work_category(work_index, new_category):
            """修改成果的分类"""
            if work_index is None:
                return "⚠️ 请输入成果序号"
            
            work_index = int(work_index)
            
            # 先加载所有成果确认索引有效
            works = ensure_categories(WORKS_FILE)
            works_sorted = sorted(works, key=lambda w: w.get('timestamp', ''), reverse=True)
            
            if work_index < 0 or work_index >= len(works_sorted):
                return f"⚠️ 序号无效：共有 {len(works_sorted)} 条成果，序号范围 0-{len(works_sorted)-1}"
            
            # 找到原始 works 列表中对应的位置
            target_work = works_sorted[work_index]
            target_ts = target_work.get('timestamp', '')
            target_char = target_work.get('char_id', '')
            
            # 读取原始列表，找到匹配项的索引
            try:
                with open(WORKS_FILE, 'r', encoding='utf-8') as f:
                    original_works = json.load(f)
            except Exception:
                return "❌ 读取成果文件失败"
            
            original_index = -1
            for i, w in enumerate(original_works):
                if w.get('timestamp', '') == target_ts and w.get('char_id', '') == target_char:
                    original_index = i
                    break
            
            if original_index < 0:
                return "❌ 未找到对应成果"
            
            success, msg = save_work_category(WORKS_FILE, original_index, new_category)
            if success:
                # 重新加载表格
                return msg
            else:
                return msg
        
        def on_works_refresh():
            """刷新成果列表"""
            return load_works_table("all")
        
        def export_all_works():
            """导出全部成果"""
            try:
                works = ensure_categories(WORKS_FILE)
                if not works:
                    return "⚠️ 暂无成果可导出"
                
                os.makedirs(DOWNLOADS_DIR, exist_ok=True)
                
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"all_works_{timestamp}.txt"
                filepath = os.path.join(DOWNLOADS_DIR, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write("=" * 60 + "\n")
                    f.write("心理疗愈编辑部 - 全部成果导出\n")
                    f.write(f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"共 {len(works)} 条成果\n")
                    f.write("=" * 60 + "\n\n")
                    
                    # 按栏目分组
                    by_category = {}
                    for work in works:
                        cat = work.get('category', '散文')
                        if cat not in by_category:
                            by_category[cat] = []
                        by_category[cat].append(work)
                    
                    for cat, cat_works in by_category.items():
                        f.write(f"\n【{cat}】({len(cat_works)}篇)\n")
                        f.write("-" * 40 + "\n")
                        for i, work in enumerate(cat_works, 1):
                            f.write(f"\n--- 第{i}篇 / {work.get('char_name', '')} / {work.get('timestamp', '')} ---\n")
                            f.write(work.get('content', ''))
                            f.write("\n")
                
                return f"✅ 全部成果已导出：{filename}"
                
            except Exception as e:
                return f"❌ 导出失败：{str(e)}"
        
        # ==================== 成果库页面功能结束 ====================

        # ==================== 新增：杂志出刊功能 ====================
        MAGAZINES_DIR = os.path.join(os.path.dirname(__file__), "data", "magazines")
        
        def collect_all_works():
            """
            【收集所有成果】
            - 读取 data/works.json 下所有保存的成果
            - 按栏目分类自动分类（诗歌/散文/心理疗愈/艺术专栏）
            - 返回分类后的成果字典
            """
            try:
                # 使用新的分类系统
                works = ensure_categories(WORKS_FILE)
                
                if not works:
                    return {
                        '诗歌': [],
                        '散文': [],
                        '心理疗愈': [],
                        '艺术专栏': []
                    }, "⚠️ 暂无保存的成果，请先在聊天工作区保存一些成果"
                
                # 按栏目分类整理
                categorized = categorize_works_by_category(works)
                
                total_count = sum(len(v) for v in categorized.values())
                return categorized, f"✅ 已收集 {total_count} 条成果\n\n- 诗歌：{len(categorized['诗歌'])}篇\n- 散文：{len(categorized['散文'])}篇\n- 心理疗愈：{len(categorized['心理疗愈'])}篇\n- 艺术专栏：{len(categorized['艺术专栏'])}篇"
                
            except Exception as e:
                print(f"[收集成果] 错误: {e}")
                return {
                    '诗歌': [],
                    '散文': [],
                    '心理疗愈': [],
                    '艺术专栏': []
                }, f"❌ 收集失败：{str(e)}"
        
        def generate_magazine_preview(mag_name, mag_issue, mag_theme, preface, template_name, include_images, categorized_works):
            """
            【生成预览】
            - 使用指定模板渲染完整杂志 HTML
            - 按栏目分组排列文章：诗歌、散文、心理疗愈、艺术专栏
            """
            try:
                # 使用模板系统生成 HTML
                html_content = generate_magazine_html(
                    template_name,
                    mag_name,
                    mag_issue,
                    mag_theme,
                    preface,
                    categorized_works,
                    include_images=include_images
                )
                
                # 在预览容器中包裹一下
                preview_html = f'''
                <div style="max-width: 900px; margin: 0 auto; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                    {html_content}
                </div>
                '''
                
                return preview_html
                
            except Exception as e:
                print(f"[生成预览] 错误: {e}")
                import traceback
                traceback.print_exc()
                return f'<div style="color: red; padding: 20px;">生成预览失败：{str(e)}</div>'
                print(f"[生成预览] 错误: {e}")
                return f'<div style="color: red; padding: 20px;">生成预览失败：{str(e)}</div>'
        
        def save_magazine_draft(mag_name, mag_issue, mag_theme, preface, categorized_works):
            """
            【保存草稿】
            - 将当前杂志状态保存到 data/magazines/
            - 文件名格式：{刊名}_{刊期}_{时间戳}.json
            """
            try:
                # 确保目录存在
                if not os.path.exists(MAGAZINES_DIR):
                    os.makedirs(MAGAZINES_DIR, exist_ok=True)
                
                # 生成文件名
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{mag_name}_{mag_issue}_{timestamp}.json".replace('/', '_').replace('\\', '_')
                filepath = os.path.join(MAGAZINES_DIR, filename)
                
                # 构建杂志数据
                magazine_data = {
                    'name': mag_name,
                    'issue': mag_issue,
                    'theme': mag_theme,
                    'preface': preface,
                    'works': categorized_works,
                    'saved_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                # 保存文件
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(magazine_data, f, ensure_ascii=False, indent=2)
                
                return f"✅ 草稿已保存：{filename}"
                
            except Exception as e:
                print(f"[保存草稿] 错误: {e}")
                return f"❌ 保存失败：{str(e)}"
        
        def export_magazine_to_pdf(mag_name, mag_issue, mag_theme, preface, template_name, include_images, categorized_works):
            """
            【导出为PDF】双保险方案
            - 主方案：使用WeasyPrint将HTML转换为PDF（使用选定模板）
            - 备用方案：如果WeasyPrint失败，自动切换到ReportLab
            - PDF尺寸：A4
            - 自动生成页码和页眉（显示刊名）
            - 保留所有文字格式和段落结构
            """
            try:
                # 定义PDF导出目录
                PDF_EXPORTS_DIR = os.path.join(os.path.dirname(__file__), "data", "pdf_exports")
                
                # 确保目录存在
                if not os.path.exists(PDF_EXPORTS_DIR):
                    os.makedirs(PDF_EXPORTS_DIR, exist_ok=True)
                
                # 生成文件名
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{mag_name}_{mag_issue}_{timestamp}.pdf".replace('/', '_').replace('\\', '_')
                filepath = os.path.join(PDF_EXPORTS_DIR, filename)
                
                # 使用模板系统生成HTML
                html_content = generate_magazine_html(
                    template_name,
                    mag_name,
                    mag_issue,
                    mag_theme,
                    preface,
                    categorized_works,
                    include_images=include_images
                )
                
                # 主方案：尝试使用WeasyPrint
                try:
                    from weasyprint import HTML, CSS
                    
                    # 创建CSS样式（包含页眉页脚）
                    css_content = CSS(string='''
                        @page {
                            size: A4;
                            margin: 2cm;
                            @top-center {
                                content: "''' + mag_name + '''";
                                font-size: 10pt;
                                color: #666;
                            }
                            @bottom-center {
                                content: counter(page);
                                font-size: 10pt;
                                color: #999;
                            }
                        }
                    ''')
                    
                    # 转换HTML为PDF
                    html_doc = HTML(string=html_content)
                    html_doc.write_pdf(filepath, stylesheets=[css_content])
                    
                    template_label = {"guofeng": "国风", "modern": "现代简约", "literary": "文艺"}.get(template_name, template_name)
                    return f"✅ PDF导出成功（WeasyPrint / {template_label}模板）：{filename}"
                    
                except ImportError:
                    # WeasyPrint未安装，切换到备用方案
                    print("[PDF导出] WeasyPrint未安装，切换到ReportLab方案")
                    return export_with_reportlab(filepath, mag_name, mag_issue, mag_theme, preface, categorized_works)
                    
                except Exception as weasy_error:
                    # WeasyPrint失败，切换到备用方案
                    print(f"[PDF导出] WeasyPrint失败: {weasy_error}，切换到ReportLab方案")
                    return export_with_reportlab(filepath, mag_name, mag_issue, mag_theme, preface, categorized_works)
                
            except Exception as e:
                print(f"[PDF导出] 错误: {e}")
                return f"❌ PDF导出失败：{str(e)}"
        
        def export_with_reportlab(filepath, mag_name, mag_issue, mag_theme, preface, categorized_works):
            """
            【备用方案】使用ReportLab生成PDF
            """
            try:
                from reportlab.lib.pagesizes import A4
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import cm
                from reportlab.lib.colors import HexColor
                from reportlab.pdfbase import pdfmetrics
                from reportlab.pdfbase.ttfonts import TTFont
                import os
                
                # 从filepath提取文件名
                filename = os.path.basename(filepath)
                
                # 兼容新旧分类键：新格式（中文键）转旧格式（英文键）
                old_categorized = {
                    'essays': categorized_works.get('散文', categorized_works.get('essays', [])),
                    'poems': categorized_works.get('诗歌', categorized_works.get('poems', [])),
                    'comments': categorized_works.get('心理疗愈', categorized_works.get('comments', [])),
                    'illustrations': categorized_works.get('艺术专栏', categorized_works.get('illustrations', [])),
                }
                categorized_works = old_categorized
                
                # 注册中文字体（尝试多个常见路径）
                font_registered = False
                font_paths = [
                    "C:/Windows/Fonts/simhei.ttf",      # 黑体
                    "C:/Windows/Fonts/simsun.ttc",       # 宋体
                    "C:/Windows/Fonts/msyh.ttc",         # 微软雅黑
                    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",  # Linux 文泉驿正黑
                    "/usr/share/fonts/truetype/arphic/simsun.ttc",  # Linux 宋体
                    "/System/Library/Fonts/PingFang.ttc",  # macOS 苹方
                    "/System/Library/Fonts/STHeiti Light.ttc",  # macOS 黑体
                ]
                
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        try:
                            pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                            font_registered = True
                            print(f"[PDF导出] 成功注册字体: {font_path}")
                            break
                        except Exception as e:
                            print(f"[PDF导出] 字体注册失败 {font_path}: {e}")
                            continue
                
                if not font_registered:
                    print("[PDF导出] 警告: 未找到中文字体，PDF可能显示乱码")
                
                # 创建PDF文档
                doc = SimpleDocTemplate(
                    filepath,
                    pagesize=A4,
                    rightMargin=2*cm,
                    leftMargin=2*cm,
                    topMargin=2*cm,
                    bottomMargin=2*cm
                )
                
                # 故事列表（存放所有内容元素）
                story = []
                
                # 定义样式
                styles = getSampleStyleSheet()
                
                # 自定义样式（使用中文字体）
                font_name = 'ChineseFont' if font_registered else 'Helvetica'
                
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontName=font_name,
                    fontSize=24,
                    textColor=HexColor('#667eea'),
                    alignment=1,  # 居中
                    spaceAfter=20
                )
                
                subtitle_style = ParagraphStyle(
                    'CustomSubtitle',
                    parent=styles['Normal'],
                    fontName=font_name,
                    fontSize=14,
                    textColor=HexColor('#666'),
                    alignment=1,
                    spaceAfter=30
                )
                
                heading_style = ParagraphStyle(
                    'CustomHeading',
                    parent=styles['Heading2'],
                    fontName=font_name,
                    fontSize=16,
                    textColor=HexColor('#667eea'),
                    spaceBefore=20,
                    spaceAfter=10,
                    borderWidth=1,
                    borderColor=HexColor('#667eea'),
                    borderPadding=5
                )
                
                normal_style = ParagraphStyle(
                    'CustomNormal',
                    parent=styles['Normal'],
                    fontName=font_name,
                    fontSize=12,
                    leading=20,
                    spaceAfter=10
                )
                
                # 封面
                story.append(Paragraph(mag_name, title_style))
                story.append(Paragraph(mag_issue, subtitle_style))
                story.append(Paragraph(f"本期主题：{mag_theme}", normal_style))
                story.append(Spacer(1, 2*cm))
                story.append(PageBreak())
                
                # 卷首语
                story.append(Paragraph("📖 卷首语", heading_style))
                if preface:
                    for line in preface.split('\n'):
                        if line.strip():
                            story.append(Paragraph(line, normal_style))
                else:
                    story.append(Paragraph("暂无卷首语", normal_style))
                story.append(Spacer(1, 1*cm))
                
                # 疗愈散文
                story.append(Paragraph("📝 疗愈散文", heading_style))
                if categorized_works['essays']:
                    for idx, essay in enumerate(categorized_works['essays'], 1):
                        story.append(Paragraph(f"<b>{idx}. {essay.get('char_name', '佚名')} - {essay.get('role', '')}</b>", normal_style))
                        story.append(Paragraph(f"<i>{essay.get('timestamp', '')}</i>", normal_style))
                        content_lines = essay.get('content', '').split('\n')
                        for line in content_lines:
                            if line.strip():
                                story.append(Paragraph(line, normal_style))
                        story.append(Spacer(1, 10))
                else:
                    story.append(Paragraph("暂无散文作品", normal_style))
                story.append(PageBreak())
                
                # 诗歌专栏
                story.append(Paragraph("✒️ 诗歌专栏", heading_style))
                if categorized_works['poems']:
                    for idx, poem in enumerate(categorized_works['poems'], 1):
                        story.append(Paragraph(f"<b>{idx}. {poem.get('char_name', '佚名')} - {poem.get('role', '')}</b>", normal_style))
                        content_lines = poem.get('content', '').split('\n')
                        for line in content_lines:
                            if line.strip():
                                story.append(Paragraph(line, normal_style))
                        story.append(Spacer(1, 10))
                else:
                    story.append(Paragraph("暂无诗歌作品", normal_style))
                story.append(PageBreak())
                
                # 评论专栏
                story.append(Paragraph("💬 评论专栏", heading_style))
                if categorized_works['comments']:
                    for idx, comment in enumerate(categorized_works['comments'], 1):
                        story.append(Paragraph(f"<b>{idx}. {comment.get('char_name', '佚名')} - {comment.get('role', '')}</b>", normal_style))
                        content_lines = comment.get('content', '').split('\n')
                        for line in content_lines:
                            if line.strip():
                                story.append(Paragraph(line, normal_style))
                        story.append(Spacer(1, 10))
                else:
                    story.append(Paragraph("暂无评论作品", normal_style))
                story.append(PageBreak())
                
                # 艺术插图说明
                story.append(Paragraph("🎨 艺术插图说明", heading_style))
                if categorized_works['illustrations']:
                    for idx, ill in enumerate(categorized_works['illustrations'], 1):
                        story.append(Paragraph(f"<b>{idx}. {ill.get('char_name', '佚名')} - {ill.get('role', '')}</b>", normal_style))
                        content_lines = ill.get('content', '').split('\n')
                        for line in content_lines:
                            if line.strip():
                                story.append(Paragraph(line, normal_style))
                        story.append(Spacer(1, 10))
                else:
                    story.append(Paragraph("暂无插图说明", normal_style))
                
                # 生成PDF
                doc.build(story)
                
                return f"✅ PDF导出成功（ReportLab）：{filename}"
                
            except ImportError:
                return "❌ PDF导出失败：ReportLab未安装，请运行 pip install reportlab"
            except Exception as e:
                print(f"[ReportLab导出] 错误: {e}")
                return f"❌ PDF导出失败（ReportLab）：{str(e)}"
        
        def generate_full_magazine_html(mag_name, mag_issue, mag_theme, preface, categorized_works):
            """
            生成完整的杂志HTML（用于WeasyPrint转换）
            """
            html = f'''
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    @page {{
                        size: A4;
                        margin: 2cm;
                    }}
                    body {{
                        font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
                        font-size: 12pt;
                        line-height: 1.8;
                        margin: 0;
                        padding: 0;
                    }}
                    .cover {{
                        text-align: center;
                        padding: 60px 20px;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        page-break-after: always;
                    }}
                    .cover h1 {{
                        font-size: 48px;
                        margin-bottom: 20px;
                    }}
                    .cover p {{
                        font-size: 24px;
                        opacity: 0.9;
                    }}
                    .section {{
                        margin-bottom: 40px;
                        page-break-inside: avoid;
                    }}
                    .section h2 {{
                        color: #667eea;
                        border-bottom: 3px solid #667eea;
                        padding-bottom: 10px;
                        font-size: 18pt;
                    }}
                    .work-card {{
                        margin-bottom: 30px;
                        padding: 20px;
                        background: #fff;
                        border: 1px solid #e0e0e0;
                        border-radius: 8px;
                        page-break-inside: avoid;
                    }}
                    .work-card h3 {{
                        color: #333;
                        margin-bottom: 10px;
                        font-size: 14pt;
                    }}
                    .work-card .timestamp {{
                        font-size: 10pt;
                        color: #999;
                        margin-bottom: 15px;
                    }}
                    .preface {{
                        padding: 20px;
                        background: #f8f9fa;
                        border-left: 4px solid #667eea;
                        border-radius: 5px;
                    }}
                    .footer {{
                        text-align: center;
                        padding: 30px;
                        color: #999;
                        border-top: 2px solid #e0e0e0;
                        margin-top: 40px;
                    }}
                </style>
            </head>
            <body>
                <!-- 封面 -->
                <div class="cover">
                    <h1>{mag_name}</h1>
                    <p>{mag_issue}</p>
                    <p style="margin-top: 30px;">本期主题：{mag_theme}</p>
                </div>
                
                <!-- 卷首语 -->
                <div class="section">
                    <h2>📖 卷首语</h2>
                    <div class="preface">
                        {preface if preface else '<p style="color: #999;">暂无卷首语</p>'}
                    </div>
                </div>
                
                <!-- 疗愈散文 -->
                <div class="section">
                    <h2>📝 疗愈散文</h2>
            '''
            
            if categorized_works['essays']:
                for idx, essay in enumerate(categorized_works['essays'], 1):
                    html += f'''
                    <div class="work-card">
                        <h3>{idx}. {essay.get('char_name', '佚名')} - {essay.get('role', '')}</h3>
                        <p class="timestamp">{essay.get('timestamp', '')}</p>
                        <div style="white-space: pre-wrap;">{essay.get('content', '')}</div>
                    </div>
                    '''
            else:
                html += '<p style="color: #999; text-align: center; padding: 20px;">暂无散文作品</p>'
            
            html += '''
                </div>
                
                <!-- 诗歌专栏 -->
                <div class="section">
                    <h2>✒️ 诗歌专栏</h2>
            '''
            
            if categorized_works['poems']:
                for idx, poem in enumerate(categorized_works['poems'], 1):
                    html += f'''
                    <div class="work-card">
                        <h3>{idx}. {poem.get('char_name', '佚名')} - {poem.get('role', '')}</h3>
                        <div style="white-space: pre-wrap; font-style: italic;">{poem.get('content', '')}</div>
                    </div>
                    '''
            else:
                html += '<p style="color: #999; text-align: center; padding: 20px;">暂无诗歌作品</p>'
            
            html += '''
                </div>
                
                <!-- 评论专栏 -->
                <div class="section">
                    <h2>💬 评论专栏</h2>
            '''
            
            if categorized_works['comments']:
                for idx, comment in enumerate(categorized_works['comments'], 1):
                    html += f'''
                    <div class="work-card">
                        <h3>{idx}. {comment.get('char_name', '佚名')} - {comment.get('role', '')}</h3>
                        <div style="white-space: pre-wrap;">{comment.get('content', '')}</div>
                    </div>
                    '''
            else:
                html += '<p style="color: #999; text-align: center; padding: 20px;">暂无评论作品</p>'
            
            html += '''
                </div>
                
                <!-- 艺术插图说明 -->
                <div class="section">
                    <h2>🎨 艺术插图说明</h2>
            '''
            
            if categorized_works['illustrations']:
                for idx, ill in enumerate(categorized_works['illustrations'], 1):
                    html += f'''
                    <div class="work-card">
                        <h3>{idx}. {ill.get('char_name', '佚名')} - {ill.get('role', '')}</h3>
                        <div style="white-space: pre-wrap;">{ill.get('content', '')}</div>
                    </div>
                    '''
            else:
                html += '<p style="color: #999; text-align: center; padding: 20px;">暂无插图说明</p>'
            
            html += '''
                </div>
                
                <!-- 页脚 -->
                <div class="footer">
                    <p>— 完 —</p>
                    <p style="font-size: 10pt;">《心理疗愈编辑部》出品</p>
                </div>
            </body>
            </html>
            '''
            
            return html
        # ==================== 杂志出刊功能结束 ====================

        def format_conversation_history(messages, char_id=None):
            """Format messages into HTML for display"""
            if not messages:
                return '<div style="text-align: center; color: #999; padding: 20px;">暂无对话记录</div>'
            
            html = '<div style="padding: 10px;">'
            for idx, msg in enumerate(messages):
                role = msg.get('role', '')
                content = msg.get('content', '')
                timestamp = msg.get('timestamp', '')
                
                if role == 'user':
                    html += f'''
                    <div style="display: flex; justify-content: flex-end; margin-bottom: 15px;">
                        <div style="max-width: 70%; background: #667eea; color: white; padding: 10px 15px; border-radius: 15px 15px 0 15px; box-shadow: 0 2px 5px rgba(0,0,0,0.1);">
                            <div>{content}</div>
                            <div style="font-size: 10px; opacity: 0.7; text-align: right; margin-top: 5px;">{timestamp}</div>
                        </div>
                    </div>
                    '''
                else:
                    html += f'''
                    <div style="display: flex; justify-content: flex-start; margin-bottom: 15px;">
                        <div style="max-width: 70%; background: #f0f0f0; color: #333; padding: 10px 15px; border-radius: 15px 15px 15px 0; box-shadow: 0 2px 5px rgba(0,0,0,0.1);">
                            <div>{content}</div>
                            <div style="font-size: 10px; opacity: 0.7; text-align: right; margin-top: 5px;">{timestamp}</div>
                        </div>
                    </div>
                    '''
            html += '</div>'
            return html

        def generate_ai_response(character, user_message, history):
            """生成AI回复（调用Ollama API）"""
            name = character.get('name', '员工')
            personality = character.get('personality', '')
            writing_style = character.get('writing_style', '')
            char_id = character.get('id', '')
            
            # 获取作品参考片段
            work_segment = get_random_work_segment(char_id)
            
            # 拼接System Prompt
            system_prompt = f"你是{name}。"
            system_prompt += f"你的性格：{personality}"
            system_prompt += f"你的写作风格：{writing_style}"
            
            if work_segment:
                system_prompt += f"参考作品：{work_segment}"
            
            system_prompt += "请用你的身份和风格回复用户。"
            
            try:
                ollama_messages = [{"role": "system", "content": system_prompt}]
                
                for msg in history[-10:]:
                    if msg['role'] == 'user':
                        ollama_messages.append({"role": "user", "content": msg['content']})
                    elif msg['role'] == 'assistant':
                        ollama_messages.append({"role": "assistant", "content": msg['content']})
                
                ollama_messages.append({"role": "user", "content": user_message})
                
                response = requests.post(
                    "http://localhost:11434/api/chat",
                    json={"model": "qwen2.5:3b", "messages": ollama_messages, "stream": False},
                    timeout=60
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get('message', {}).get('content', '').strip()
                else:
                    return "抱歉，我现在无法回应。请稍后再试。"
                    
            except Exception as e:
                print(f"[错误] AI回复生成失败: {e}")
                return "（系统提示：生成回复时出错）"

        def send_message(char_id, user_message):
            """发送消息并获取AI回复"""
            if not char_id or not user_message or not user_message.strip():
                return "", ""
            
            staff = load_staff()
            if char_id not in staff:
                return "", "该员工不存在"
            
            character = None
            for ch in characters:
                if ch['id'] == char_id:
                    character = ch
                    break
            
            if not character:
                return "", "找不到角色信息"
            
            messages = load_conversation(char_id)
            
            user_msg = {
                'role': 'user',
                'content': user_message,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            messages.append(user_msg)
            
            ai_response = generate_ai_response(character, user_message, messages)
            
            ai_msg = {
                'role': 'assistant',
                'content': ai_response,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            messages.append(ai_msg)
            
            save_conversation(char_id, messages[-10:])
            
            history_html = format_conversation_history(messages, char_id)
            
            return "", history_html

        def clear_chat(char_id):
            """清空对话历史"""
            if not char_id:
                return "", "请先选择员工"
            
            save_conversation(char_id, [])
            return "", "对话已清空"

        def select_chat_staff(char_id):
            """选择聊天员工并初始化界面"""
            if not char_id:
                return gr.update(visible=False), "", ""
            
            staff = load_staff()
            if char_id not in staff:
                return gr.update(visible=False), "", ""
            
            character = None
            for ch in characters:
                if ch['id'] == char_id:
                    character = ch
                    break
            
            if not character:
                return gr.update(visible=False), "", ""
            
            messages = load_conversation(char_id)
            history_html = format_conversation_history(messages, char_id)
            
            header_html = f'''
            <div style="display: flex; align-items: center; padding: 15px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; margin-bottom: 15px; color: white;">
                <div style="width: 60px; height: 60px; border-radius: 50%; background: white; display: flex; align-items: center; justify-content: center; font-size: 30px; margin-right: 15px;">
                    👤
                </div>
                <div>
                    <div style="font-size: 20px; font-weight: bold;">{character['name']}</div>
                    <div style="font-size: 14px; opacity: 0.9;">{staff[char_id]['role']}</div>
                </div>
            </div>
            '''
            
            return gr.update(visible=True), header_html, history_html

        def update_work_buttons(char_id):
            """根据员工岗位更新工作按钮的可见性"""
            if not char_id:
                return (gr.update(visible=False), gr.update(visible=False), gr.update(visible=False),
                        gr.update(visible=False), gr.update(visible=False), gr.update(visible=False))
            
            staff = load_staff()
            if char_id not in staff:
                return (gr.update(visible=False), gr.update(visible=False), gr.update(visible=False),
                        gr.update(visible=False), gr.update(visible=False), gr.update(visible=False))
            
            role = staff[char_id]['role']
            
            if role == "诗词编辑":
                return (gr.update(visible=True), gr.update(visible=True), gr.update(visible=False),
                        gr.update(visible=False), gr.update(visible=False), gr.update(visible=False))
            elif role == "散文家":
                return (gr.update(visible=True), gr.update(visible=False), gr.update(visible=True),
                        gr.update(visible=False), gr.update(visible=False), gr.update(visible=False))
            elif role == "插图师":
                return (gr.update(visible=True), gr.update(visible=False), gr.update(visible=False),
                        gr.update(visible=True), gr.update(visible=False), gr.update(visible=False))
            elif role == "副主编":
                return (gr.update(visible=True), gr.update(visible=False), gr.update(visible=False),
                        gr.update(visible=False), gr.update(visible=True), gr.update(visible=False))
            else:
                return (gr.update(visible=True), gr.update(visible=False), gr.update(visible=False),
                        gr.update(visible=False), gr.update(visible=False), gr.update(visible=True))

        def handle_work_button_click(char_id, work_type):
            """处理工作按钮点击，返回对应的prompt"""
            prompts = {
                "create_poem": "请创作一首疗愈心灵的现代诗，要求意境优美，能够抚慰人心。",
                "custom_poem": "请写一首关于指定主题的诗歌。",
                "create_essay": "请写一篇关于心灵疗愈的散文，用温暖的文字治愈读者的心灵。",
                "custom_essay": "请写一篇关于指定主题的随笔散文。",
                "design_illustration": "请为一个心理疗愈主题设计插图方案，描述插图的构图、色彩和寓意。",
                "custom_illustration": "请为指定主题设计一个插图方案。",
                "daily_report": "请生成今日编辑部工作日报，总结今天的工作成果和进展。",
                "collect_results": "请收集并整理目前所有的创作成果，形成一份完整的成果汇总报告。",
                "start_work": "请开始你的工作，展示你的专业能力。"
            }
            return prompts.get(work_type, "请开始你的工作。")

        def show_theme_modal(char_id, work_type):
            """显示主题输入对话框"""
            if not char_id:
                return gr.update(visible=False), "", ""
            return gr.update(visible=True), work_type, ""

        def confirm_theme(theme, work_type, char_id):
            """确认主题并发送工作请求"""
            if not theme or not theme.strip():
                return gr.update(visible=False), "", "主题不能为空"
            
            work_theme_value = theme.strip()
            
            if work_type == "custom_poem":
                prompt = f"请以「{work_theme_value}」为主题，创作一首疗愈心灵的诗歌。"
            elif work_type == "custom_essay":
                prompt = f"请以「{work_theme_value}」为主题，写一篇疗愈心灵的随笔散文。"
            elif work_type == "custom_illustration":
                prompt = f"请为「{work_theme_value}」这个主题设计一个插图方案，包括构图、色彩搭配和象征意义。"
            else:
                prompt = "请开始你的工作。"
            
            return gr.update(visible=False), prompt, ""

        def load_staff_table():
            """加载员工列表表格数据"""
            staff = load_staff()
            if not staff:
                return [["暂无员工", "-", "-"]]
            
            rows = []
            for s in staff.values():
                rows.append([s['name'], s['role'], s['recruited_time']])
            return rows

        def update_staff_choices():
            """更新员工选择下拉框"""
            staff = load_staff()
            choices = [(f"{s['name']} - {s['role']}", s['id']) for s in staff.values()]
            return gr.update(choices=choices)

        def adjust_staff_role(staff_id, new_role):
            """调整员工岗位"""
            if not staff_id or not new_role:
                return "请选择员工和新岗位"
            
            staff = load_staff()
            if staff_id not in staff:
                return "该员工不存在"
            
            old_role = staff[staff_id]['role']
            staff[staff_id]['role'] = new_role
            save_staff(staff)
            
            return f"已将 {staff[staff_id]['name']} 的岗位从 {old_role} 调整为 {new_role}"

        # ==================== 事件处理器 ====================
        
        # Tab 1: 作家艺术家库 - 初始化列表
        demo.load(fn=update_char_selector, inputs=[], outputs=[char_selector])
        
        char_selector.change(fn=on_char_select, inputs=[char_selector], outputs=[recruit_action_btn, fire_action_btn, details_md, selected_char_id])
        view_detail_btn.click(fn=lambda cid: on_char_select(cid)[2], inputs=[selected_char_id], outputs=[details_md])
        recruit_action_btn.click(fn=handle_recruit_click, inputs=[selected_char_id], outputs=[recruit_panel, selected_char_id, recruit_char_name])
        fire_action_btn.click(
            fn=handle_fire_click, 
            inputs=[selected_char_id], 
            outputs=[
                char_selector,      # 1. 角色选择器
                recruit_panel,      # 2. 招募面板
                fire_action_btn,    # 3. 辞退按钮
                recruit_message,    # 4. 提示消息
                details_md,         # 5. 角色详情（新增）
                staff_table,        # 6. 员工表格（新增）
                chat_staff_select   # 7. 聊天员工选择器（新增）
            ]
        )
        cancel_recruit_btn.click(fn=close_recruit_modal, inputs=[], outputs=[recruit_panel, selected_char_id, recruit_char_name])
        confirm_recruit_btn.click(fn=confirm_recruitment, inputs=[selected_char_id, role_dropdown], outputs=[recruit_panel, selected_char_id, recruit_char_name, recruit_message])

        # Tab 2: 编辑部管理 - 初始化列表
        demo.load(fn=load_staff_table, inputs=[], outputs=[staff_table])
        demo.load(fn=update_staff_choices, inputs=[], outputs=[staff_select])
        
        refresh_btn.click(fn=load_staff_table, inputs=[], outputs=[staff_table])
        refresh_btn.click(fn=update_staff_choices, inputs=[], outputs=[staff_select])
        adjust_btn.click(fn=adjust_staff_role, inputs=[staff_select, new_role_select], outputs=[adjust_result])
        adjust_btn.click(fn=load_staff_table, inputs=[], outputs=[staff_table])
        adjust_btn.click(fn=update_staff_choices, inputs=[], outputs=[staff_select])

        # Tab 3: 聊天工作区 - 初始化列表
        demo.load(fn=update_staff_choices, inputs=[], outputs=[chat_staff_select])
        
        chat_staff_select.change(fn=select_chat_staff, inputs=[chat_staff_select], outputs=[chat_container, chat_header, chat_history_html])
        chat_staff_select.change(fn=update_work_buttons, inputs=[chat_staff_select], outputs=[work_buttons_container, poet_buttons, essayist_buttons, illustrator_buttons, deputy_editor_buttons, general_work_btn_row])

        send_btn.click(fn=send_message, inputs=[chat_staff_select, chat_input], outputs=[chat_input, chat_history_html])
        chat_input.submit(fn=send_message, inputs=[chat_staff_select, chat_input], outputs=[chat_input, chat_history_html])
        clear_chat_btn.click(fn=clear_chat, inputs=[chat_staff_select], outputs=[chat_history_html, loading_indicator])

        # 工作按钮事件
        create_poem_btn.click(fn=lambda cid: ("", send_message(cid, handle_work_button_click(cid, "create_poem"))[1]), inputs=[chat_staff_select], outputs=[chat_input, chat_history_html])
        custom_poem_btn.click(fn=lambda cid: show_theme_modal(cid, "custom_poem"), inputs=[chat_staff_select], outputs=[theme_modal, theme_work_type, theme_input])
        create_essay_btn.click(fn=lambda cid: ("", send_message(cid, handle_work_button_click(cid, "create_essay"))[1]), inputs=[chat_staff_select], outputs=[chat_input, chat_history_html])
        custom_essay_btn.click(fn=lambda cid: show_theme_modal(cid, "custom_essay"), inputs=[chat_staff_select], outputs=[theme_modal, theme_work_type, theme_input])
        design_illustration_btn.click(fn=lambda cid: ("", send_message(cid, handle_work_button_click(cid, "design_illustration"))[1]), inputs=[chat_staff_select], outputs=[chat_input, chat_history_html])
        custom_illustration_btn.click(fn=lambda cid: show_theme_modal(cid, "custom_illustration"), inputs=[chat_staff_select], outputs=[theme_modal, theme_work_type, theme_input])
        generate_daily_report_btn.click(fn=lambda cid: ("", send_message(cid, handle_work_button_click(cid, "daily_report"))[1]), inputs=[chat_staff_select], outputs=[chat_input, chat_history_html])
        collect_results_btn.click(fn=lambda cid: ("", send_message(cid, handle_work_button_click(cid, "collect_results"))[1]), inputs=[chat_staff_select], outputs=[chat_input, chat_history_html])
        start_work_btn.click(fn=lambda cid: ("", send_message(cid, handle_work_button_click(cid, "start_work"))[1]), inputs=[chat_staff_select], outputs=[chat_input, chat_history_html])

        # 主题确认
        confirm_theme_btn.click(fn=confirm_theme, inputs=[theme_input, theme_work_type, chat_staff_select], outputs=[theme_modal, chat_input, loading_indicator])
        confirm_theme_btn.click(fn=lambda prompt, _: send_message(chat_staff_select.value, prompt) if prompt else ("", ""), inputs=[chat_input, chat_staff_select], outputs=[chat_input, chat_history_html])
        cancel_theme_btn.click(fn=lambda: (gr.update(visible=False), "", ""), inputs=[], outputs=[theme_modal, theme_input, theme_work_type])

        # ==================== 新增：成果保存和导出事件处理器 ====================
        save_work_btn.click(fn=save_current_work, inputs=[chat_staff_select], outputs=[work_action_result])
        
        export_work_btn.click(fn=export_current_work, inputs=[chat_staff_select], outputs=[work_action_result])
        # ==================== 成果保存和导出事件处理器结束 ====================

        # ==================== 新增：杂志出刊事件处理器 ====================
        # 使用State来存储收集的成果
        magazine_works_state = gr.State({
            '诗歌': [],
            '散文': [],
            '心理疗愈': [],
            '艺术专栏': []
        })
        
        # 收集所有成果
        collect_all_btn.click(
            fn=collect_all_works,
            inputs=[],
            outputs=[magazine_works_state, magazine_status]
        )
        collect_all_btn.click(
            fn=lambda: gr.update(visible=True),
            inputs=[],
            outputs=[magazine_status]
        )
        
        # 生成预览
        preview_btn.click(
            fn=generate_magazine_preview,
            inputs=[magazine_name, magazine_issue, magazine_theme, preface_text, magazine_template, magazine_include_images, magazine_works_state],
            outputs=[magazine_preview_html]
        )
        
        # 保存草稿
        save_draft_btn.click(
            fn=save_magazine_draft,
            inputs=[magazine_name, magazine_issue, magazine_theme, preface_text, magazine_works_state],
            outputs=[magazine_status]
        )
        save_draft_btn.click(
            fn=lambda: gr.update(visible=True),
            inputs=[],
            outputs=[magazine_status]
        )
        
        # 导出PDF
        export_pdf_btn.click(
            fn=export_magazine_to_pdf,
            inputs=[magazine_name, magazine_issue, magazine_theme, preface_text, magazine_template, magazine_include_images, magazine_works_state],
            outputs=[magazine_status]
        )
        export_pdf_btn.click(
            fn=lambda: gr.update(visible=True),
            inputs=[],
            outputs=[magazine_status]
        )
        # ==================== 杂志出刊事件处理器结束 ====================
        
        # ==================== 成果库事件处理器 ====================
        
        # 页面加载时初始化成果库
        demo.load(
            fn=load_works_table,
            inputs=[],
            outputs=[works_table]
        )
        
        # 刷新按钮
        works_refresh_btn.click(
            fn=on_works_refresh,
            inputs=[],
            outputs=[works_table]
        )
        
        # 分类筛选变化
        category_filter.change(
            fn=on_category_filter_change,
            inputs=[category_filter],
            outputs=[works_table]
        )
        
        # 更新分类按钮
        update_category_btn.click(
            fn=on_update_work_category,
            inputs=[work_index_input, new_category_select],
            outputs=[category_status_md]
        )
        
        # 更新分类后刷新表格
        update_category_btn.click(
            fn=lambda cat: load_works_table(cat),
            inputs=[category_filter],
            outputs=[works_table]
        )
        
        # 导出全部成果
        export_all_btn.click(
            fn=export_all_works,
            inputs=[],
            outputs=[category_status_md]
        )
        
        # ==================== 成果库事件处理器结束 ====================

    return demo


if __name__ == "__main__":
    app = create_app()
    app.launch(
        server_name="127.0.0.1",
        server_port=7862,  # 修改端口为7862，避免与SD服务(7860/7861)冲突
        inbrowser=True
    )
