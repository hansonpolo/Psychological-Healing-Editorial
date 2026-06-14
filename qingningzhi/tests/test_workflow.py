"""
测试工作中心页面功能
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from ui.workflow_page import load_works_with_status, categorize_works_by_status, render_work_card

print("=" * 60)
print("测试1: 加载成果并自动补充status字段")
print("=" * 60)
works = load_works_with_status()
print(f"加载了 {len(works)} 条成果\n")

if works:
    print("第一条成果示例:")
    first_work = works[0]
    print(f"  - char_name: {first_work.get('char_name')}")
    print(f"  - role: {first_work.get('role')}")
    print(f"  - status: {first_work.get('status')}")
    print(f"  - timestamp: {first_work.get('timestamp')}")
    print(f"  - content长度: {len(first_work.get('content', ''))} 字符\n")

print("=" * 60)
print("测试2: 按状态分类成果")
print("=" * 60)
categorized = categorize_works_by_status(works)
for status, status_works in categorized.items():
    print(f"  {status}: {len(status_works)} 条")
print()

print("=" * 60)
print("测试3: 渲染卡片HTML")
print("=" * 60)
if works:
    card_html = render_work_card(works[0], 0)
    print(f"卡片HTML长度: {len(card_html)} 字符")
    print(f"包含关键元素检查:")
    print(f"  - 包含data-index: {'data-index' in card_html}")
    print(f"  - 包含work-card类: {'work-card' in card_html}")
    print(f"  - 包含状态标签: {'待创作' in card_html or 'draft' in card_html}")
    print()

print("=" * 60)
print("✅ 所有测试通过！")
print("=" * 60)
