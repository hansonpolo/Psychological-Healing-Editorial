"""
杂志模板系统模块
提供三套可切换的杂志 HTML 模板，兼容 WeasyPrint PDF 导出
"""

import os
import base64

# 项目根目录（相对于本文件位置：core/ -> ../）
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _resolve_image_path(image_path):
    """
    解析图片路径为绝对路径
    - 优先尝试原路径
    - 再尝试相对于项目根目录的路径
    - 返回绝对路径，找不到返回 None
    """
    if not image_path:
        return None
    
    # 尝试原路径
    if os.path.isabs(image_path):
        if os.path.exists(image_path):
            return image_path
    else:
        # 尝试相对当前目录
        if os.path.exists(image_path):
            return os.path.abspath(image_path)
        else:
            # 尝试相对项目根目录
            project_path = os.path.join(_PROJECT_ROOT, image_path)
            if os.path.exists(project_path):
                return project_path
    
    return None


def _image_to_base64(image_path):
    """
    将图片转为 base64 data URL
    - 兼容 Web 预览和 WeasyPrint PDF 导出
    - 失败返回 None
    """
    abs_path = _resolve_image_path(image_path)
    if not abs_path:
        return None
    
    try:
        with open(abs_path, 'rb') as f:
            img_bytes = f.read()
        ext = os.path.splitext(abs_path)[1].lower().lstrip('.')
        if ext == 'jpg':
            ext = 'jpeg'
        if ext not in ('png', 'jpeg', 'webp', 'gif'):
            ext = 'png'  # 默认 png
        b64 = base64.b64encode(img_bytes).decode('ascii')
        return f"data:image/{ext};base64,{b64}"
    except Exception as e:
        print(f"[杂志模板] 图片转 base64 失败: {image_path}, {e}")
        return None


# 模板列表
MAGAZINE_TEMPLATES = [
    ("guofeng", "国风模板"),
    ("modern", "现代简约模板"),
    ("literary", "文艺杂志模板")
]


def _get_common_style():
    """通用基础样式"""
    return """
        @page {
            size: A4;
            margin: 2cm;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            padding: 0;
        }
        .page-break { page-break-after: always; }
        .no-break { page-break-inside: avoid; }
        img { max-width: 100%; height: auto; }
    """


def _guofeng_style():
    """国风模板样式"""
    return _get_common_style() + """
        body {
            font-family: 'STKaiti', 'KaiTi', 'SimSun', 'Songti SC', serif;
            font-size: 12pt;
            line-height: 2;
            background: #FDF5E6;
            color: #3A2A1A;
        }

        /* 封面 */
        .cover {
            text-align: center;
            padding: 80px 40px;
            min-height: 80vh;
            background: 
                linear-gradient(135deg, rgba(253, 245, 230, 0.9) 0%, rgba(245, 222, 179, 0.9) 100%),
                repeating-linear-gradient(0deg, transparent, transparent 28px, rgba(139, 69, 19, 0.05) 28px, rgba(139, 69, 19, 0.05) 29px);
            border: 8px double #8B4513;
            position: relative;
            page-break-after: always;
        }
        .cover::before, .cover::after {
            content: "";
            position: absolute;
            width: 60px;
            height: 60px;
            border: 3px solid #8B0000;
        }
        .cover::before {
            top: 20px;
            left: 20px;
            border-right: none;
            border-bottom: none;
        }
        .cover::after {
            bottom: 20px;
            right: 20px;
            border-left: none;
            border-top: none;
        }
        .cover h1 {
            font-size: 56px;
            color: #8B0000;
            margin-bottom: 30px;
            letter-spacing: 8px;
            text-shadow: 2px 2px 4px rgba(139, 0, 0, 0.2);
            font-weight: normal;
        }
        .cover .issue {
            font-size: 20px;
            color: #5C4033;
            margin-bottom: 50px;
            letter-spacing: 4px;
        }
        .cover .theme {
            font-size: 24px;
            color: #2F4F4F;
            margin-top: 40px;
            letter-spacing: 6px;
            border-top: 2px solid #8B4513;
            border-bottom: 2px solid #8B4513;
            padding: 15px 0;
            display: inline-block;
        }
        .cover .seal {
            display: inline-block;
            margin-top: 60px;
            padding: 10px 20px;
            border: 3px solid #8B0000;
            color: #8B0000;
            font-size: 18px;
            letter-spacing: 4px;
            transform: rotate(-5deg);
        }

        /* 栏目页 */
        .section-page {
            text-align: center;
            padding: 100px 40px;
            min-height: 70vh;
            page-break-after: always;
            position: relative;
            background: linear-gradient(180deg, #FDF5E6 0%, #F5DEB3 50%, #FDF5E6 100%);
        }
        .section-page::before {
            content: "❋";
            position: absolute;
            top: 30px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 32px;
            color: #8B0000;
        }
        .section-page::after {
            content: "❋";
            position: absolute;
            bottom: 30px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 32px;
            color: #8B0000;
        }
        .section-page h2 {
            font-size: 42px;
            color: #2F4F4F;
            letter-spacing: 12px;
            margin-bottom: 30px;
            font-weight: normal;
            border-bottom: none;
        }
        .section-page .decoration {
            font-size: 24px;
            color: #8B4513;
            letter-spacing: 20px;
            margin: 40px 0;
        }
        .section-page .subtitle {
            font-size: 16px;
            color: #5C4033;
            letter-spacing: 4px;
            margin-top: 50px;
        }

        /* 文章卡片 */
        .article {
            margin-bottom: 40px;
            padding: 25px;
            background: rgba(255, 250, 240, 0.6);
            border-left: 4px solid #8B0000;
            border-right: 1px solid #D2B48C;
            border-top: 1px solid #D2B48C;
            border-bottom: 1px solid #D2B48C;
            page-break-inside: avoid;
        }
        .article h3 {
            font-size: 20pt;
            color: #2F4F4F;
            margin-bottom: 10px;
            text-align: center;
            letter-spacing: 4px;
            font-weight: normal;
        }
        .article .meta {
            text-align: center;
            font-size: 10pt;
            color: #8B4513;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 1px dashed #D2B48C;
        }

        /* 诗歌居中样式 */
        .poem-content {
            text-align: center;
            white-space: pre-wrap;
            line-height: 2.5;
            font-size: 13pt;
            letter-spacing: 2px;
            padding: 20px 40px;
            color: #3A2A1A;
        }

        /* 散文双栏样式 */
        .essay-content {
            column-count: 2;
            column-gap: 30px;
            column-rule: 1px solid #D2B48C;
            text-align: justify;
            white-space: pre-wrap;
            text-indent: 2em;
            line-height: 2;
        }

        /* 插图 */
        .article-image {
            text-align: center;
            margin: 20px 0;
        }
        .article-image img {
            max-width: 80%;
            border: 3px solid #D2B48C;
            padding: 5px;
            background: white;
        }

        /* 卷首语 */
        .preface {
            padding: 30px;
            background: rgba(245, 222, 179, 0.4);
            border: 2px solid #8B4513;
            margin: 30px 0;
            position: relative;
        }
        .preface::before {
            content: "「";
            position: absolute;
            top: 10px;
            left: 15px;
            font-size: 48px;
            color: #8B0000;
            line-height: 1;
        }
        .preface::after {
            content: "」";
            position: absolute;
            bottom: -10px;
            right: 15px;
            font-size: 48px;
            color: #8B0000;
            line-height: 1;
        }
        .preface-content {
            padding: 20px 30px;
            text-indent: 2em;
            line-height: 2;
        }

        /* 页脚 */
        .footer {
            text-align: center;
            padding: 30px;
            color: #8B4513;
            border-top: 2px double #8B4513;
            margin-top: 40px;
            font-size: 10pt;
            letter-spacing: 3px;
        }
    """


def _modern_style():
    """现代简约模板样式"""
    return _get_common_style() + """
        body {
            font-family: 'Microsoft YaHei', 'PingFang SC', 'Helvetica Neue', Arial, sans-serif;
            font-size: 12pt;
            line-height: 1.7;
            background: #ffffff;
            color: #333333;
        }

        /* 封面 */
        .cover {
            text-align: left;
            padding: 100px 60px;
            min-height: 80vh;
            background: #ffffff;
            position: relative;
            page-break-after: always;
            border-bottom: none;
        }
        .cover::after {
            content: "";
            position: absolute;
            bottom: 0;
            left: 0;
            width: 100%;
            height: 4px;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        }
        .cover h1 {
            font-size: 52px;
            color: #1a1a1a;
            margin-bottom: 20px;
            font-weight: 300;
            letter-spacing: 2px;
        }
        .cover .issue {
            font-size: 16px;
            color: #666666;
            margin-bottom: 80px;
            font-weight: 300;
            letter-spacing: 1px;
        }
        .cover .theme {
            font-size: 28px;
            color: #667eea;
            margin-top: 40px;
            font-weight: 300;
            letter-spacing: 1px;
        }
        .cover .accent-line {
            width: 60px;
            height: 3px;
            background: #667eea;
            margin: 30px 0;
        }

        /* 栏目页 */
        .section-page {
            text-align: left;
            padding: 80px 0;
            page-break-after: always;
            background: #ffffff;
        }
        .section-page h2 {
            font-size: 36px;
            color: #1a1a1a;
            font-weight: 300;
            margin-bottom: 15px;
            letter-spacing: 2px;
        }
        .section-page .accent-line {
            width: 40px;
            height: 2px;
            background: #667eea;
            margin-bottom: 30px;
        }
        .section-page .subtitle {
            font-size: 14px;
            color: #999999;
            font-weight: 300;
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        /* 文章卡片 - 简洁无边框 */
        .article {
            margin-bottom: 50px;
            padding: 0;
            background: #ffffff;
            page-break-inside: avoid;
        }
        .article h3 {
            font-size: 20pt;
            color: #1a1a1a;
            margin-bottom: 8px;
            font-weight: 400;
        }
        .article .meta {
            font-size: 10pt;
            color: #999999;
            margin-bottom: 20px;
            font-weight: 300;
        }
        .article .divider {
            width: 30px;
            height: 1px;
            background: #e0e0e0;
            margin-bottom: 20px;
        }

        /* 诗歌样式 */
        .poem-content {
            text-align: left;
            white-space: pre-wrap;
            line-height: 2;
            font-size: 12pt;
            padding-left: 20px;
            border-left: 2px solid #667eea;
            color: #444444;
        }

        /* 散文样式 - 单栏简洁 */
        .essay-content {
            text-align: justify;
            white-space: pre-wrap;
            text-indent: 2em;
            line-height: 1.8;
            color: #333333;
        }

        /* 图文混排 */
        .article-figure {
            margin: 25px 0;
            text-align: center;
        }
        .article-figure img {
            max-width: 100%;
            border-radius: 4px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        .article-figure .caption {
            font-size: 10pt;
            color: #999999;
            margin-top: 10px;
            font-style: italic;
        }

        /* 卷首语 */
        .preface {
            padding: 30px;
            background: #f8f9fa;
            border-radius: 8px;
            margin: 30px 0;
        }
        .preface-content {
            line-height: 1.8;
            color: #555555;
        }

        /* 页脚 */
        .footer {
            text-align: center;
            padding: 30px;
            color: #cccccc;
            border-top: 1px solid #f0f0f0;
            margin-top: 40px;
            font-size: 10pt;
            font-weight: 300;
            letter-spacing: 1px;
        }
    """


def _literary_style():
    """文艺杂志模板样式"""
    return _get_common_style() + """
        body {
            font-family: 'SimSun', 'Songti SC', 'Georgia', 'Times New Roman', serif;
            font-size: 11pt;
            line-height: 2;
            background: #f5f5f5;
            color: #2c2c2c;
        }

        /* 封面 */
        .cover {
            text-align: center;
            padding: 120px 40px;
            min-height: 80vh;
            background: #f5f5f5;
            page-break-after: always;
            position: relative;
        }
        .cover h1 {
            font-size: 48px;
            color: #1a1a1a;
            margin-bottom: 30px;
            font-weight: normal;
            letter-spacing: 10px;
        }
        .cover .issue {
            font-size: 14px;
            color: #666666;
            margin-bottom: 100px;
            letter-spacing: 4px;
        }
        .cover .theme {
            font-size: 20px;
            color: #4a4a4a;
            margin-top: 60px;
            letter-spacing: 6px;
            font-style: italic;
        }
        .cover .ornament {
            font-size: 28px;
            color: #999999;
            margin: 50px 0;
            letter-spacing: 15px;
        }

        /* 栏目页 - 大留白 */
        .section-page {
            text-align: center;
            padding: 150px 40px 50px 40px;
            min-height: 70vh;
            page-break-after: always;
            background: #f5f5f5;
        }
        .section-page h2 {
            font-size: 32px;
            color: #1a1a1a;
            letter-spacing: 8px;
            margin-bottom: 30px;
            font-weight: normal;
        }
        .section-page .section-number {
            font-size: 80px;
            color: #e0e0e0;
            font-weight: bold;
            line-height: 1;
            margin-bottom: 20px;
        }
        .section-page .subtitle {
            font-size: 12px;
            color: #999999;
            letter-spacing: 6px;
            margin-top: 50px;
            text-transform: uppercase;
        }

        /* 文章 - 大留白 */
        .article {
            margin-bottom: 80px;
            padding: 30px 50px;
            background: #ffffff;
            page-break-inside: avoid;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        }
        .article h3 {
            font-size: 22pt;
            color: #1a1a1a;
            margin-bottom: 15px;
            text-align: center;
            font-weight: normal;
            letter-spacing: 3px;
        }
        .article .meta {
            text-align: center;
            font-size: 9pt;
            color: #999999;
            margin-bottom: 30px;
            text-transform: uppercase;
            letter-spacing: 2px;
        }

        /* 诗歌 - 居左有缩进 */
        .poem-content {
            text-align: left;
            white-space: pre-wrap;
            line-height: 2.5;
            font-size: 12pt;
            padding: 20px 60px;
            font-style: italic;
            color: #3a3a3a;
        }

        /* 散文 - 优雅排版 */
        .essay-content {
            text-align: justify;
            white-space: pre-wrap;
            text-indent: 2em;
            line-height: 2;
            color: #2c2c2c;
        }

        /* 插图 */
        .article-image {
            text-align: center;
            margin: 40px -50px;
            padding: 20px;
            background: #fafafa;
        }
        .article-image img {
            max-width: 90%;
        }

        /* 卷首语 */
        .preface {
            padding: 40px 60px;
            background: #ffffff;
            margin: 40px 0;
            border-top: 1px solid #ddd;
            border-bottom: 1px solid #ddd;
        }
        .preface-title {
            text-align: center;
            font-size: 14px;
            color: #999;
            letter-spacing: 4px;
            margin-bottom: 20px;
            text-transform: uppercase;
        }
        .preface-content {
            text-indent: 2em;
            line-height: 2;
            font-style: italic;
            color: #4a4a4a;
        }

        /* 页脚 */
        .footer {
            text-align: center;
            padding: 50px 30px;
            color: #cccccc;
            margin-top: 60px;
            font-size: 9pt;
            letter-spacing: 4px;
        }
        .footer .ornament {
            font-size: 18px;
            margin-bottom: 20px;
            letter-spacing: 10px;
        }
    """


def _get_style(template_name):
    """获取指定模板的样式"""
    if template_name == "guofeng":
        return _guofeng_style()
    elif template_name == "modern":
        return _modern_style()
    elif template_name == "literary":
        return _literary_style()
    else:
        return _guofeng_style()


def _is_poem_content(content):
    """判断内容是否为诗歌（短行多）"""
    lines = [l for l in content.split('\n') if l.strip()]
    if len(lines) < 4:
        return False
    short_lines = [l for l in lines if len(l.strip()) < 25]
    return len(short_lines) / len(lines) > 0.6


def _render_article(work, template_name, include_image=True):
    """渲染单篇文章"""
    content = work.get('content', '')
    char_name = work.get('char_name', '佚名')
    role = work.get('role', '')
    timestamp = work.get('timestamp', '')
    image_path = work.get('image_path', '')
    category = work.get('category', '')
    
    # 提取标题
    title = ""
    body = content
    for line in content.split('\n'):
        line_stripped = line.strip()
        if line_stripped.startswith('#'):
            title = line_stripped.lstrip('#').strip()
            # 去掉标题行后的内容作为正文
            body = content[content.find(line) + len(line):].strip()
            break
    
    if not title:
        # 取前15字作为标题
        title = content[:15] + "..." if len(content) > 15 else content
        body = content
    
    # 判断内容类型
    is_poem = category == "诗歌" or _is_poem_content(content)
    
    # 内容样式
    if is_poem:
        content_class = "poem-content"
    else:
        content_class = "essay-content"
    
    # 插图 HTML
    image_html = ""
    if include_image and image_path:
        img_data_url = _image_to_base64(image_path)
        if img_data_url:
            image_html = f'''
            <div class="article-image">
                <img src="{img_data_url}" alt="{title}">
            </div>
            '''
    
    return f'''
    <article class="article">
        <h3>{title}</h3>
        <div class="meta">{char_name} · {role} · {timestamp}</div>
        {image_html}
        <div class="{content_class}">{body}</div>
    </article>
    '''


def _render_section_page(category_name, template_name, index):
    """渲染栏目页"""
    if template_name == "guofeng":
        decorations = {
            "诗歌": "～ 诗意人生 ～",
            "散文": "～ 随笔漫谈 ～",
            "心理疗愈": "～ 心灵驿站 ～",
            "艺术专栏": "～ 艺苑撷英 ～"
        }
        return f'''
        <div class="section-page">
            <h2>{category_name}</h2>
            <div class="decoration">❈ ❈ ❈</div>
            <div class="subtitle">{decorations.get(category_name, '')}</div>
        </div>
        '''
    elif template_name == "modern":
        return f'''
        <div class="section-page">
            <h2>{category_name}</h2>
            <div class="accent-line"></div>
            <div class="subtitle">Section {index:02d}</div>
        </div>
        '''
    else:  # literary
        romans = ["I", "II", "III", "IV", "V", "VI"]
        return f'''
        <div class="section-page">
            <div class="section-number">{romans[index-1] if index-1 < len(romans) else index}</div>
            <h2>{category_name}</h2>
            <div class="subtitle">— 第 {index} 辑 —</div>
        </div>
        '''


def generate_magazine_html(template_name, mag_name, mag_issue, mag_theme, preface, categorized_works, include_images=True):
    """
    生成杂志 HTML
    
    Args:
        template_name: 模板名称 (guofeng/modern/literary)
        mag_name: 杂志名称
        mag_issue: 刊期
        mag_theme: 本期主题
        preface: 卷首语
        categorized_works: 分类后的成果字典 {category: [works]}
        include_images: 是否包含插图
    
    Returns:
        完整的 HTML 字符串
    """
    style = _get_style(template_name)
    
    # 封面
    if template_name == "guofeng":
        cover_html = f'''
        <div class="cover">
            <h1>{mag_name}</h1>
            <div class="issue">{mag_issue}</div>
            <div class="seal">心灵之旅</div>
            <div class="theme">{mag_theme}</div>
        </div>
        '''
    elif template_name == "modern":
        cover_html = f'''
        <div class="cover">
            <div class="issue">{mag_issue}</div>
            <h1>{mag_name}</h1>
            <div class="accent-line"></div>
            <div class="theme">{mag_theme}</div>
        </div>
        '''
    else:  # literary
        cover_html = f'''
        <div class="cover">
            <h1>{mag_name}</h1>
            <div class="ornament">· · ·</div>
            <div class="issue">{mag_issue}</div>
            <div class="theme">{mag_theme}</div>
        </div>
        '''
    
    # 卷首语
    if template_name == "guofeng":
        preface_html = f'''
        <div class="section">
            <h2 style="text-align: center; font-size: 24pt; color: #2F4F4F; letter-spacing: 6px; font-weight: normal;">卷首语</h2>
            <div class="preface">
                <div class="preface-content">{preface if preface else '<p style="color: #999; text-align: center;">暂无卷首语</p>'}</div>
            </div>
        </div>
        '''
    elif template_name == "modern":
        preface_html = f'''
        <div class="section">
            <h2 style="font-size: 24px; font-weight: 300; color: #1a1a1a; margin-bottom: 20px;">卷首语</h2>
            <div class="accent-line" style="width: 30px; height: 2px; background: #667eea; margin-bottom: 20px;"></div>
            <div class="preface">
                <div class="preface-content">{preface if preface else '<p style="color: #999;">暂无卷首语</p>'}</div>
            </div>
        </div>
        '''
    else:  # literary
        preface_html = f'''
        <div class="section">
            <div class="preface">
                <div class="preface-title">PREFACE</div>
                <div class="preface-content">{preface if preface else '<p style="color: #999; text-align: center;">暂无卷首语</p>'}</div>
            </div>
        </div>
        '''
    
    # 各栏目内容
    sections_html = ""
    section_index = 1
    
    # 栏目顺序
    category_order = ["诗歌", "散文", "心理疗愈", "艺术专栏"]
    
    for category in category_order:
        works = categorized_works.get(category, [])
        if not works:
            continue
        
        # 栏目页
        sections_html += _render_section_page(category, template_name, section_index)
        
        # 文章列表
        for work in works:
            sections_html += _render_article(work, template_name, include_images)
        
        section_index += 1
    
    # 页脚
    if template_name == "guofeng":
        footer_html = '''
        <div class="footer">
            ❖ 完 ❖
            <br>
            《心理疗愈编辑部》出品
        </div>
        '''
    elif template_name == "modern":
        footer_html = '''
        <div class="footer">
            — THE END —
            <br>
            Editorial Department
        </div>
        '''
    else:  # literary
        footer_html = '''
        <div class="footer">
            <div class="ornament">— ✦ —</div>
            THE END
        </div>
        '''
    
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>{mag_name} - {mag_issue}</title>
        <style>{style}</style>
    </head>
    <body>
        {cover_html}
        <div style="page-break-after: always;"></div>
        {preface_html}
        <div style="page-break-after: always;"></div>
        {sections_html}
        {footer_html}
    </body>
    </html>
    '''
    
    return html


# 兼容旧接口
def generate_full_magazine_html(mag_name, mag_issue, mag_theme, preface, categorized_works):
    """
    旧接口兼容：使用默认模板（国风）生成杂志 HTML
    
    注意：旧的 categorized_works 使用 essays/poems/comments/illustrations 键，
    新接口使用 诗歌/散文/心理疗愈/艺术专栏 键。这里做兼容转换。
    """
    # 转换旧格式到新格式
    new_categorized = {
        "诗歌": categorized_works.get('poems', []),
        "散文": categorized_works.get('essays', []),
        "心理疗愈": [],
        "艺术专栏": categorized_works.get('comments', []) + categorized_works.get('illustrations', [])
    }
    
    return generate_magazine_html(
        "guofeng",
        mag_name,
        mag_issue,
        mag_theme,
        preface,
        new_categorized,
        include_images=False
    )


import os  # 在文件末尾导入，避免循环导入
