"""
【测试脚本】验证作品参考功能
运行此脚本测试作品读取和随机抽取是否正常
"""
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import load_character_works, get_random_work_segment, DATA_DIR

print("=" * 60)
print("作品参考功能测试")
print("=" * 60)
print()

# 测试角色列表
test_chars = ['libai', 'luxun', 'sushi', 'vangogh']

for char_id in test_chars:
    print(f"\n【测试角色】{char_id}")
    print("-" * 60)
    
    # 检查文件是否存在
    works_file = os.path.join(DATA_DIR, char_id, "works.txt")
    exists = os.path.exists(works_file)
    print(f"文件路径: {works_file}")
    print(f"文件存在: {'✅ 是' if exists else '❌ 否'}")
    
    if exists:
        # 测试读取作品
        paragraphs = load_character_works(char_id)
        print(f"段落数量: {len(paragraphs)}")
        
        if paragraphs:
            print(f"\n随机抽取3次结果：")
            for i in range(3):
                segment = get_random_work_segment(char_id)
                print(f"  {i+1}. {segment[:50]}...")
        else:
            print("⚠️  文件为空或读取失败")
    else:
        print("ℹ️  该角色没有works.txt文件，将使用基础提示词")
    
    print()

print("=" * 60)
print("测试完成！")
print("=" * 60)
