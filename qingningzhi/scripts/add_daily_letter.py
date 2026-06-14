import os
import json
import random

# 读取原文件
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义每日来信功能代码
daily_letter_code = '''
        # ==================== 新增：每日来信功能 ====================
        LETTERS_FILE = os.path.join(os.path.dirname(__file__), "data", "letters.json")
        
        def generate_daily_letter():
            """
            【生成每日来信】
            - 随机选择一位已招募的员工
            - 该员工给主编写一句10-30字的问候或感悟
            - 内容符合该员工的性格和风格
            - 保存到data/letters.json
            """
            try:
                # 加载员工数据
                staff = load_staff()
                
                if not staff:
                    return "暂无已招募的员工，请先在作家艺术家库中招募员工。"
                
                # 随机选择一位员工
                char_id = random.choice(list(staff.keys()))
                employee = staff[char_id]
                name = employee.get('name', '未知')
                role = employee.get('role', '未分配')
                
                # 加载角色详细信息
                characters = load_characters()
                char_info = None
                for ch in characters:
                    if ch.get('id') == char_id:
                        char_info = ch
                        break
                
                if not char_info:
                    return f"{name}（{role}）：主编您好，今日工作顺利，愿您心情愉快！"
                
                # 根据角色性格和风格生成个性化问候
                personality = char_info.get('personality', '')
                writing_style = char_info.get('writing_style', '')
                
                # 预定义的问候语模板（根据不同风格）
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
                
                # 根据写作风格选择合适的问候类型
                style_lower = writing_style.lower()
                if any(word in style_lower for word in ['诗', '浪漫', '意境', '抒情']):
                    greeting_type = 'poetic'
                elif any(word in style_lower for word in ['哲', '思辨', '深刻', '思考']):
                    greeting_type = 'philosophical'
                elif any(word in style_lower for word in ['温暖', '治愈', '温馨', '柔和']):
                    greeting_type = 'warm'
                else:
                    greeting_type = 'encouraging'
                
                # 随机选择一条问候语
                letter_content = random.choice(greetings[greeting_type])
                
                # 保存到来信历史
                save_letter_history(char_id, name, role, letter_content)
                
                return letter_content
                
            except Exception as e:
                print(f"[生成来信] 错误: {e}")
                return "主编您好，祝您工作顺利，心情愉快！"
        
        def save_letter_history(char_id, name, role, content):
            """保存来信历史"""
            try:
                # 确保目录存在
                letters_dir = os.path.dirname(LETTERS_FILE)
                if not os.path.exists(letters_dir):
                    os.makedirs(letters_dir, exist_ok=True)
                
                # 读取现有历史
                letters_list = []
                if os.path.exists(LETTERS_FILE):
                    with open(LETTERS_FILE, 'r', encoding='utf-8') as f:
                        letters_list = json.load(f)
                
                # 添加新来信
                letter_record = {
                    "char_id": char_id,
                    "name": name,
                    "role": role,
                    "content": content,
                    "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "date": datetime.now().strftime('%Y年%m月%d日')
                }
                letters_list.append(letter_record)
                
                # 只保留最近50条
                if len(letters_list) > 50:
                    letters_list = letters_list[-50:]
                
                # 保存
                with open(LETTERS_FILE, 'w', encoding='utf-8') as f:
                    json.dump(letters_list, f, ensure_ascii=False, indent=2)
                
            except Exception as e:
                print(f"[保存来信历史] 错误: {e}")
        # ==================== 每日来信功能结束 ====================
'''

# 找到插入位置（在副主编日报功能之前）
insert_marker = '        # ==================== 新增：副主编日报功能 ===================='

if insert_marker in content:
    new_content = content.replace(insert_marker, daily_letter_code + '\n' + insert_marker)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("✅ 每日来信功能代码添加成功！")
else:
    print("❌ 未找到插入位置")
