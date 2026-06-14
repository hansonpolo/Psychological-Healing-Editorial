import os
import json

# 读取原文件
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义日报功能代码
daily_report_code = '''
        # ==================== 新增：副主编日报功能 ====================
        DAILY_REPORTS_FILE = os.path.join(os.path.dirname(__file__), "data", "daily_reports.json")
        
        def generate_deputy_editor_report():
            """
            【生成今日日报】
            - 今日日期
            - 编辑部总人数
            - 今日完成成果数量
            - 员工状态列表（姓名+岗位+状态）
            - 待处理事项
            - 一句鼓励的话
            - 语气正式但亲切，符合副主编身份
            """
            try:
                # 获取当前日期
                today = datetime.now().strftime('%Y年%m月%d日')
                weekday = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][datetime.now().weekday()]
                
                # 加载员工数据
                staff = load_staff()
                total_count = len(staff)
                
                # 统计今日成果数量
                works_file = os.path.join(os.path.dirname(__file__), "data", "works.json")
                today_count = 0
                if os.path.exists(works_file):
                    with open(works_file, 'r', encoding='utf-8') as f:
                        all_works = json.load(f)
                        today_date = datetime.now().strftime('%Y-%m-%d')
                        for work in all_works:
                            if work.get('timestamp', '').startswith(today_date):
                                today_count += 1
                
                # 构建员工状态列表
                staff_status_list = []
                for char_id, info in staff.items():
                    name = info.get('name', '未知')
                    role = info.get('role', '未分配')
                    recruit_time = info.get('recruit_time', '')
                    staff_status_list.append(f"  * {name} - {role}（在职）")
                
                # 待处理事项（示例）
                pending_items = [
                    "  1. 审核本期杂志稿件",
                    "  2. 协调各部门工作进度",
                    "  3. 准备下周选题会议",
                    "  4. 跟进插图设计方案"
                ]
                
                # 鼓励的话（随机选择）
                encouragements = [
                    "愿我们继续以文字为药，以心灵为引，治愈更多需要帮助的人。",
                    "每一篇作品都是心灵的礼物，感谢大家的辛勤付出。",
                    "让我们携手前行，用温暖的语言点亮读者的内心世界。",
                    "创作是一场修行，愿我们在文字中找到内心的宁静与力量。",
                    "今天的努力，将成为明天读者心中的光。"
                ]
                encouragement = random.choice(encouragements)
                
                # 构建日报内容
                report_content = f"""【心理疗愈编辑部 · 工作日报】

日期：{today}（{weekday}）

{'━' * 40}

编辑部概况
  * 总人数：{total_count}人
  * 今日完成成果：{today_count}条

{'━' * 40}

员工状态

{chr(10).join(staff_status_list)}

{'━' * 40}

待处理事项

{chr(10).join(pending_items)}

{'━' * 40}

主编寄语

{encouragement}

{'━' * 40}

                                    副主编办公室
                                    {datetime.now().strftime('%H:%M')}
"""
                
                # 保存到成果库
                save_daily_report_to_works(report_content)
                
                # 保存日报历史
                save_daily_report_history(today, report_content)
                
                return report_content
                
            except Exception as e:
                print(f"[生成日报] 错误: {e}")
                return f"生成失败：{str(e)}"
        
        def save_daily_report_to_works(report_content):
            """将日报保存到成果库"""
            try:
                works_file = os.path.join(os.path.dirname(__file__), "data", "works.json")
                
                # 确保目录存在
                works_dir = os.path.dirname(works_file)
                if not os.path.exists(works_dir):
                    os.makedirs(works_dir, exist_ok=True)
                
                # 读取现有成果
                works_list = []
                if os.path.exists(works_file):
                    with open(works_file, 'r', encoding='utf-8') as f:
                        works_list = json.load(f)
                
                # 构建日报数据
                report_data = {
                    "char_id": "deputy_editor",
                    "char_name": "副主编",
                    "role": "副主编",
                    "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "content": report_content
                }
                
                # 追加到列表
                works_list.append(report_data)
                
                # 保存
                with open(works_file, 'w', encoding='utf-8') as f:
                    json.dump(works_list, f, ensure_ascii=False, indent=2)
                
                print(f"[保存日报] 已保存到成果库")
                
            except Exception as e:
                print(f"[保存日报] 错误: {e}")
        
        def save_daily_report_history(date_str, report_content):
            """保存日报历史记录"""
            try:
                # 确保目录存在
                reports_dir = os.path.dirname(DAILY_REPORTS_FILE)
                if not os.path.exists(reports_dir):
                    os.makedirs(reports_dir, exist_ok=True)
                
                # 读取现有历史
                reports_list = []
                if os.path.exists(DAILY_REPORTS_FILE):
                    with open(DAILY_REPORTS_FILE, 'r', encoding='utf-8') as f:
                        reports_list = json.load(f)
                
                # 添加新日报
                report_record = {
                    "date": date_str,
                    "content": report_content,
                    "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                reports_list.append(report_record)
                
                # 只保留最近30条
                if len(reports_list) > 30:
                    reports_list = reports_list[-30:]
                
                # 保存
                with open(DAILY_REPORTS_FILE, 'w', encoding='utf-8') as f:
                    json.dump(reports_list, f, ensure_ascii=False, indent=2)
                
            except Exception as e:
                print(f"[保存日报历史] 错误: {e}")
        
        def get_latest_report_summary():
            """获取最新日报摘要，用于首页显示"""
            try:
                if not os.path.exists(DAILY_REPORTS_FILE):
                    return None
                
                with open(DAILY_REPORTS_FILE, 'r', encoding='utf-8') as f:
                    reports_list = json.load(f)
                
                if not reports_list:
                    return None
                
                # 获取最新一条
                latest = reports_list[-1]
                date = latest.get('date', '')
                content = latest.get('content', '')
                
                # 提取关键信息作为摘要
                lines = content.split('\\n')
                summary_lines = []
                for line in lines[:15]:  # 取前15行
                    if line.strip():
                        summary_lines.append(line)
                
                summary = '\\n'.join(summary_lines)
                return f"**{date}**\\n\\n{summary}"
                
            except Exception as e:
                print(f"[获取日报摘要] 错误: {e}")
                return None
        # ==================== 副主编日报功能结束 ====================
'''

# 找到插入位置（在杂志出刊功能之前）
insert_marker = '        # ==================== 新增：杂志出刊功能 ===================='

if insert_marker in content:
    new_content = content.replace(insert_marker, daily_report_code + '\n' + insert_marker)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("✅ 日报功能代码添加成功！")
else:
    print("❌ 未找到插入位置")
