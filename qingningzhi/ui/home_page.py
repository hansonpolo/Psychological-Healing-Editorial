"""
首页模块
显示每日来信和应用介绍
"""

import gradio as gr


def create_home_page(daily_letter):
    """
    创建首页
    
    Args:
        daily_letter: 每日来信内容
    
    Returns:
        (letter_display, app_intro)
    """
    
    with gr.Column():
        # 每日来信区域
        with gr.Group(elem_classes=["daily-letter-box"]):
            gr.Markdown("### 💌 今日来信", elem_classes=["letter-title"])
            letter_display = gr.Markdown(
                daily_letter if daily_letter else "暂无来信",
                elem_classes=["letter-content"]
            )
        
        gr.Markdown("---")
        
        # 应用介绍
        with gr.Group(elem_classes=["app-intro-box"]):
            gr.Markdown("### 📖 关于《心理疗愈编辑部》")
            app_intro = gr.Markdown("""
**欢迎回来，主编！**

这是一个基于AI的心理疗愈内容创作平台，您可以：

1. **招募作家艺术家** - 从古今中外的文学艺术大师中选择您的编辑团队成员
2. **管理工作团队** - 为每位成员分配专属岗位，调整职责分工
3. **聊天生成内容** - 与AI角色对话，生成符合其风格的疗愈内容
4. **保存工作成果** - 将优质内容保存到成果库，用于后续杂志编辑
5. **生成精美杂志** - 自动分类整理成果，生成专业排版的电子杂志
6. **导出PDF文档** - 一键导出高质量PDF，支持打印和分享

**特色功能：**
- 🎭 角色个性化：每个AI角色都有独特的性格、写作风格和说话方式
- 📝 作品参考：系统会自动参考角色的代表作品，确保风格一致性
- 📊 智能分类：根据岗位自动将成果归类到不同栏目
- 🎨 国风设计：采用中国传统美学风格，营造温馨治愈的阅读体验

祝您创作愉快！✨
            """, elem_classes=["intro-text"])
    
    return letter_display, app_intro
