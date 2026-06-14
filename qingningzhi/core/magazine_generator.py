"""
杂志生成器模块
从 app.py 中提取杂志生成的纯 HTML 拼接逻辑
"""


def generate_full_magazine_html(mag_name, mag_issue, mag_theme, preface, categorized_works):
    """
    生成完整的杂志HTML（用于WeasyPrint转换）
    
    Args:
        mag_name: 杂志名称
        mag_issue: 刊期
        mag_theme: 本期主题
        preface: 卷首语
        categorized_works: 分类后的成果字典
    
    Returns:
        完整的 HTML 字符串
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
