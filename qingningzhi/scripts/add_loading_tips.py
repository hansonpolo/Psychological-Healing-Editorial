import os

# 读取原文件
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义个性化加载提示函数
loading_tips_code = '''
        # ==================== 新增：个性化加载提示功能 ====================
        def get_personalized_loading_tip(char_id):
            """
            【获取个性化加载提示】
            根据角色ID返回对应的加载提示文本
            """
            loading_tips = {
                "libai": "李白正在举杯邀明月...",
                "sushi": "苏轼正在煮茶品茗...",
                "luxun": "鲁迅正在伏案写作...",
                "fanhua": "梵高正在调色作画...",
                "deputy_editor": "副主编正在整理文件...",
            }
            
            # 如果找不到特定角色，使用通用提示
            return loading_tips.get(char_id, "正在思考中...")
        # ==================== 个性化加载提示功能结束 ====================
'''

# 找到插入位置（在send_message函数之前）
insert_marker = '        def send_message(char_id, user_message):'

if insert_marker in content:
    new_content = content.replace(insert_marker, loading_tips_code + '\n' + insert_marker)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("✅ 个性化加载提示函数添加成功！")
else:
    print("❌ 未找到插入位置")
