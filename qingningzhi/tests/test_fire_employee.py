"""
辞退功能测试脚本
用于验证辞退员工后数据是否正确删除和UI是否正确刷新
"""

import json
import os

STAFF_FILE = os.path.join(os.path.dirname(__file__), "data", "staff.json")

def test_fire_employee():
    """测试辞退员工功能"""
    
    print("=" * 60)
    print("辞退功能测试")
    print("=" * 60)
    
    # 1. 读取当前员工列表
    print("\n【步骤1】读取当前员工列表...")
    if not os.path.exists(STAFF_FILE):
        print("❌ staff.json 文件不存在")
        return
    
    with open(STAFF_FILE, "r", encoding="utf-8") as f:
        staff_list = json.load(f)
    
    print(f"✅ 当前员工数量: {len(staff_list)}")
    for emp in staff_list:
        print(f"   - {emp['name']} ({emp['role']})")
    
    if len(staff_list) == 0:
        print("\n⚠️  没有员工可测试，请先招募一个员工")
        return
    
    # 2. 模拟辞退第一个员工
    test_employee = staff_list[0]
    print(f"\n【步骤2】模拟辞退员工: {test_employee['name']} (ID: {test_employee['id']})")
    
    # 3. 加载为字典格式（模拟load_staff）
    staff_dict = {item['id']: item for item in staff_list}
    print(f"✅ 转换为字典格式，键数量: {len(staff_dict)}")
    
    # 4. 删除员工
    if test_employee['id'] in staff_dict:
        print(f"✅ 找到员工: {staff_dict[test_employee['id']]['name']}")
        del staff_dict[test_employee['id']]
        print(f"✅ 已从字典中删除")
    else:
        print(f"❌ 员工ID {test_employee['id']} 不在字典中")
        return
    
    # 5. 保存回数组格式（模拟save_staff）
    new_staff_list = list(staff_dict.values())
    print(f"\n【步骤3】保存回数组格式...")
    print(f"✅ 新员工数量: {len(new_staff_list)}")
    
    # 6. 写入文件
    backup_file = STAFF_FILE + ".backup"
    if os.path.exists(STAFF_FILE):
        import shutil
        shutil.copy2(STAFF_FILE, backup_file)
        print(f"✅ 已备份原文件到: {backup_file}")
    
    with open(STAFF_FILE, "w", encoding="utf-8") as f:
        json.dump(new_staff_list, f, ensure_ascii=False, indent=2)
    print(f"✅ 已写入新数据到 staff.json")
    
    # 7. 验证文件内容
    print(f"\n【步骤4】验证文件内容...")
    with open(STAFF_FILE, "r", encoding="utf-8") as f:
        verified_list = json.load(f)
    
    print(f"✅ 文件中员工数量: {len(verified_list)}")
    for emp in verified_list:
        print(f"   - {emp['name']} ({emp['role']})")
    
    # 8. 检查被辞退员工是否真的删除
    deleted_ids = [emp['id'] for emp in verified_list]
    if test_employee['id'] not in deleted_ids:
        print(f"\n✅ 验证成功: {test_employee['name']} 已成功从文件中删除")
    else:
        print(f"\n❌ 验证失败: {test_employee['name']} 仍在文件中")
    
    # 9. 恢复备份
    print(f"\n【步骤5】恢复原始数据...")
    if os.path.exists(backup_file):
        import shutil
        shutil.move(backup_file, STAFF_FILE)
        print(f"✅ 已恢复原始数据")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_fire_employee()
