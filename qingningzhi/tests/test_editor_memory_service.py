"""
副主编记忆系统服务模块测试脚本

用于验证editor_memory_service.py的功能是否正常
"""

import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from services.editor_memory_service import (
    load_memory,
    save_memory,
    update_memory,
    add_staff,
    remove_staff,
    add_today_work,
    add_unfinished_work,
    add_daily_report,
    get_memory_summary
)


def test_load_and_save():
    """测试加载和保存功能"""
    print("=" * 60)
    print("测试1: 加载和保存记忆数据")
    print("=" * 60)
    
    # 测试加载（文件已存在）
    memory = load_memory()
    print(f"✓ 成功加载记忆数据")
    print(f"  数据结构: {list(memory.keys())}")
    
    # 验证字段完整性
    required_keys = ["staff_list", "today_works", "unfinished_works", "recent_reports"]
    for key in required_keys:
        assert key in memory, f"缺少必需字段: {key}"
    print(f"✓ 所有必需字段存在")
    
    # 测试保存
    test_data = {
        "staff_list": [{"id": "test_001", "name": "测试员工"}],
        "today_works": [],
        "unfinished_works": [],
        "recent_reports": []
    }
    success = save_memory(test_data)
    assert success, "保存失败"
    print(f"✓ 成功保存测试数据")
    
    # 重新加载验证
    loaded = load_memory()
    assert loaded == test_data, "保存和加载的数据不一致"
    print(f"✓ 数据一致性验证通过")
    print()


def test_update_memory():
    """测试更新特定字段"""
    print("=" * 60)
    print("测试2: 更新特定字段")
    print("=" * 60)
    
    # 测试更新 staff_list
    new_staff = [
        {"id": "libai", "name": "李白", "role": "散文家"},
        {"id": "luxun", "name": "鲁迅", "role": "专栏作家"}
    ]
    success = update_memory("staff_list", new_staff)
    assert success, "更新失败"
    print(f"✓ 成功更新 staff_list")
    
    # 验证更新结果
    memory = load_memory()
    assert len(memory["staff_list"]) == 2, "员工数量不正确"
    print(f"✓ 更新结果验证通过（员工数: {len(memory['staff_list'])}）")
    
    # 测试无效字段名
    success = update_memory("invalid_key", [])
    assert not success, "无效字段名应该返回False"
    print(f"✓ 无效字段名正确处理")
    print()


def test_add_remove_staff():
    """测试添加和移除员工"""
    print("=" * 60)
    print("测试3: 添加和移除员工")
    print("=" * 60)
    
    # 清空员工列表
    update_memory("staff_list", [])
    
    # 添加员工
    staff1 = {"id": "emp_001", "name": "员工A", "role": "诗词编辑"}
    staff2 = {"id": "emp_002", "name": "员工B", "role": "插图师"}
    
    add_staff(staff1)
    add_staff(staff2)
    print(f"✓ 成功添加2名员工")
    
    # 验证
    memory = load_memory()
    assert len(memory["staff_list"]) == 2, "员工数量不正确"
    print(f"✓ 添加验证通过")
    
    # 移除员工
    remove_staff("emp_001")
    memory = load_memory()
    assert len(memory["staff_list"]) == 1, "移除后员工数量不正确"
    assert memory["staff_list"][0]["id"] == "emp_002", "移除的员工错误"
    print(f"✓ 移除验证通过（剩余员工: {memory['staff_list'][0]['name']}）")
    print()


def test_add_works():
    """测试添加成果"""
    print("=" * 60)
    print("测试4: 添加今日成果和未完成成果")
    print("=" * 60)
    
    # 清空列表
    update_memory("today_works", [])
    update_memory("unfinished_works", [])
    
    # 添加今日成果
    work1 = {
        "id": "work_001",
        "title": "散文作品",
        "author": "李白",
        "timestamp": "2026-06-02 14:00:00"
    }
    add_today_work(work1)
    print(f"✓ 成功添加今日成果")
    
    # 添加未完成成果
    unfinished = {
        "id": "work_002",
        "title": "诗歌草稿",
        "author": "鲁迅",
        "status": "draft"
    }
    add_unfinished_work(unfinished)
    print(f"✓ 成功添加未完成成果")
    
    # 验证
    memory = load_memory()
    assert len(memory["today_works"]) == 1, "今日成果数量不正确"
    assert len(memory["unfinished_works"]) == 1, "未完成成果数量不正确"
    print(f"✓ 成果添加验证通过")
    print()


def test_daily_reports_filter():
    """测试日报自动过滤（最近7天）"""
    print("=" * 60)
    print("测试5: 日报自动过滤（最近7天）")
    print("=" * 60)
    
    from datetime import datetime, timedelta
    
    # 清空日报
    update_memory("recent_reports", [])
    
    # 添加今天的日报
    today = datetime.now().isoformat()
    report1 = {"date": today, "content": "今日工作报告"}
    add_daily_report(report1)
    print(f"✓ 添加今天日报")
    
    # 添加8天前的日报（应该被过滤掉）
    eight_days_ago = (datetime.now() - timedelta(days=8)).isoformat()
    report2 = {"date": eight_days_ago, "content": "过期报告"}
    add_daily_report(report2)
    print(f"✓ 添加8天前日报（应被过滤）")
    
    # 验证
    memory = load_memory()
    assert len(memory["recent_reports"]) == 1, "应该只保留最近7天的日报"
    assert memory["recent_reports"][0]["content"] == "今日工作报告", "保留了错误的报告"
    print(f"✓ 自动过滤验证通过（仅保留1条最近日报）")
    print()


def test_memory_summary():
    """测试获取记忆摘要"""
    print("=" * 60)
    print("测试6: 获取记忆摘要")
    print("=" * 60)
    
    summary = get_memory_summary()
    print(f"✓ 成功获取记忆摘要")
    print(f"  员工数量: {summary['staff_count']}")
    print(f"  今日成果: {summary['today_works_count']}")
    print(f"  未完成成果: {summary['unfinished_works_count']}")
    print(f"  最近日报: {summary['recent_reports_count']}")
    
    assert isinstance(summary, dict), "摘要应该是字典"
    assert "staff_count" in summary, "摘要缺少staff_count"
    print(f"✓ 摘要格式验证通过")
    print()


def test_auto_initialization():
    """测试自动初始化"""
    print("=" * 60)
    print("测试7: 自动初始化空记忆文件")
    print("=" * 60)
    
    import shutil
    
    # 备份原文件
    memory_file = os.path.join(project_root, "data", "editor_memory.json")
    backup_file = memory_file + ".backup"
    shutil.copy2(memory_file, backup_file)
    
    try:
        # 删除文件
        os.remove(memory_file)
        print(f"✓ 已删除 editor_memory.json")
        
        # 加载（应该自动创建）
        memory = load_memory()
        print(f"✓ 自动初始化成功")
        
        # 验证文件已创建
        assert os.path.exists(memory_file), "文件未自动创建"
        print(f"✓ 文件自动创建验证通过")
        
        # 验证数据结构
        required_keys = ["staff_list", "today_works", "unfinished_works", "recent_reports"]
        for key in required_keys:
            assert key in memory, f"缺少字段: {key}"
        print(f"✓ 数据结构验证通过")
        
    finally:
        # 恢复原文件
        shutil.move(backup_file, memory_file)
        print(f"✓ 已恢复原文件")
    
    print()


if __name__ == "__main__":
    print("\n🚀 开始运行副主编记忆系统服务模块测试\n")
    
    try:
        test_load_and_save()
        test_update_memory()
        test_add_remove_staff()
        test_add_works()
        test_daily_reports_filter()
        test_memory_summary()
        test_auto_initialization()
        
        print("=" * 60)
        print("✅ 所有测试通过！")
        print("=" * 60)
        
    except Exception as e:
        print("=" * 60)
        print(f"❌ 测试失败: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        sys.exit(1)
