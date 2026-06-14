"""
Prompt 模板集中管理模块
从 app.py 中提取所有 Prompt 相关模板和常量
"""

# ==================== 每日来信问候语模板 ====================
DAILY_LETTER_GREETINGS = {
    'poetic': [
        "主编安好，愿文字如春风，温暖每一颗心灵。——{name}",
        "晨起执笔，暮归读书，愿编辑部日日安宁。——{name}",
        "文字是心灵的桥梁，感谢您搭建这座桥。——{name}",
        "一纸墨香，半卷清风，愿主编心境澄明。——{name}",
    ],
    'philosophical': [
        "主编，人生如逆旅，我亦是行人，愿您从容前行。——{name}",
        "世间万物皆有裂痕，那是光照进来的地方。——{name}",
        "心若向阳，无畏悲伤；心若向暖，安之若素。——{name}",
        "真正的平静，不是避开车马喧嚣，而是在心中修篱种菊。——{name}",
    ],
    'warm': [
        "主编早安，愿今天的阳光和您一样温暖。——{name}",
        "工作再忙，也别忘了给自己泡杯热茶哦。——{name}",
        "感谢您的付出，让这个世界多了一份温柔。——{name}",
        "每一天都是新的开始，祝您今天充满力量。——{name}",
    ],
    'encouraging': [
        "主编加油！您的努力正在改变很多人的生活。——{name}",
        "坚持就是胜利，我们一起向前走吧！——{name}",
        "相信自己的力量，您比想象中更强大。——{name}",
        "每一次编辑都是对世界的温柔回应，继续吧！——{name}",
    ]
}


# ==================== 岗位专属工作按钮 Prompt 模板 ====================
WORK_BUTTON_PROMPTS = {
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


# ==================== System Prompt 构建函数 ====================
def build_system_prompt(name, personality, writing_style, work_segment=""):
    """
    构建 AI 角色的 System Prompt
    
    Args:
        name: 角色姓名
        personality: 性格特点
        writing_style: 写作风格
        work_segment: 作品参考片段（可选）
    
    Returns:
        完整的 system prompt 字符串
    """
    system_prompt = f"你是{name}。"
    system_prompt += f"你的性格：{personality}"
    system_prompt += f"你的写作风格：{writing_style}"
    
    if work_segment:
        system_prompt += f"参考作品：{work_segment}"
    
    system_prompt += "请用你的身份和风格回复用户。"
    
    return system_prompt


# ==================== 主题定制 Prompt 模板 ====================
THEME_BASED_PROMPTS = {
    "custom_poem": "请以「{theme}」为主题，创作一首疗愈心灵的诗歌。",
    "custom_essay": "请以「{theme}」为主题，写一篇疗愈心灵的随笔散文。",
    "custom_illustration": "请为「{theme}」这个主题设计一个插图方案，包括构图、色彩搭配和象征意义。"
}


def get_theme_prompt(work_type, theme):
    """
    根据工作类型和主题获取 Prompt
    
    Args:
        work_type: 工作类型（custom_poem/custom_essay/custom_illustration）
        theme: 主题内容
    
    Returns:
        格式化后的 prompt 字符串
    """
    template = THEME_BASED_PROMPTS.get(work_type)
    if template:
        return template.format(theme=theme)
    return "请开始你的工作。"
