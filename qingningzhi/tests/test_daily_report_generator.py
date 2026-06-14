"""
日报生成服务模块测试脚本

用于验证daily_report_generator.py的功能是否正常
"""

import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from services.daily_report_generator import (
    _load_staff_list,
    _load_today_works,
    _build_prompt,
    _get_today_report_path,
    has_today_report,
    get_today_report_path
)


def test_load_staff_list():
    """测试加载员工列表"""
    print("=" * 60)
    print("测试1: 加载员工列表")
    print("=" * 60)
    
    staff_list = _load_staff_list()
    print(f"✓ 成功加载员工列表")
    print(f"  员工数量: {len(staff_list)}")
    
    if staff_list:
        print(f"  第一个员工: {staff_list[0]}")
    
    assert isinstance(staff_list, list), "返回值应该是列表"
    print(f"✓ 数据类型验证通过")
    print()


def test_load_today_works():
    """测试加载今日成果"""
    print("=" * 60)
    print("测试2: 加载今日成果")
    print("=" * 60)
    
    works_list = _load_today_works()
    print(f"✓ 成功加载今日成果")
    print(f"  成果数量: {len(works_list)}")
    
    if works_list:
        print(f"  第一条成果: {works_list[0]}")
    
    assert isinstance(works_list, list), "返回值应该是列表"
    print(f"✓ 数据类型验证通过")
    print()


def test_build_prompt():
    """测试构建Prompt"""
    print("=" * 60)
    print("测试3: 构建Prompt")
    print("=" * 60)
    
    # 模拟数据
    staff_list = [
        {"name": "李白", "role": "散文家"},
        {"name": "鲁迅", "role": "专栏作家"}
    ]
    works_list = [
        {"author": "李白", "role": "散文家", "content_preview": "这是一篇优美的散文..."}
    ]
    
    prompt = _build_prompt(staff_list, works_list)
    
    print(f"✓ Prompt构建成功")
    print(f"  Prompt长度: {len(prompt)} 字符")
    
    # 验证关键内容
    assert "编辑部成员" in prompt, "Prompt应包含'编辑部成员'"
    assert "今日成果" in prompt, "Prompt应包含'今日成果'"
    assert "李白" in prompt, "Prompt应包含员工姓名"
    assert "工作概况" in prompt, "Prompt应包含格式要求"
    assert "副主编建议" in prompt, "Prompt应包含格式要求"
    
    print(f"✓ Prompt内容验证通过")
    print(f"\nPrompt预览（前500字符）:\n{prompt[:500]}...\n")
    print()


def test_report_file_path():
    """测试日报文件路径"""
    print("=" * 60)
    print("测试4: 日报文件路径")
    print("=" * 60)
    
    file_path = get_today_report_path()
    print(f"✓ 今日日报路径: {file_path}")
    
    # 验证路径格式
    assert file_path.endswith(".md"), "文件扩展名应为.md"
    assert "reports" in file_path, "路径应包含reports目录"
    
    # 检查目录是否存在
    reports_dir = os.path.dirname(file_path)
    assert os.path.exists(reports_dir), "reports目录应存在"
    print(f"✓ 目录存在性验证通过")
    print()


def test_has_today_report():
    """测试检查今日是否已生成日报"""
    print("=" * 60)
    print("测试5: 检查今日是否已生成日报")
    print("=" * 60)
    
    exists = has_today_report()
    print(f"✓ 今日日报存在状态: {exists}")
    
    assert isinstance(exists, bool), "返回值应该是布尔值"
    print(f"✓ 返回值类型验证通过")
    print()


def test_empty_data_handling():
    """测试空数据处理"""
    print("=" * 60)
    print("测试6: 空数据处理")
    print("=" * 60)
    
    # 测试空员工列表
    prompt = _build_prompt([], [])
    assert "暂无已招募员工" in prompt, "应提示无员工"
    assert "今日暂无成果" in prompt, "应提示无成果"
    print(f"✓ 空数据处理正确")
    print()


if __name__ == "__main__":
    print("\n🚀 开始运行日报生成服务模块测试\n")
    
    try:
        test_load_staff_list()
        test_load_today_works()
        test_build_prompt()
        test_report_file_path()
        test_has_today_report()
        test_empty_data_handling()
        
        print("=" * 60)
        print("✅ 所有测试通过！")
        print("=" * 60)
        print("\n注意：完整的AI调用测试需要Ollama服务运行中")
        print("请确保执行: ollama run qwen2.5:3b")
        
    except Exception as e:
        print("=" * 60)
        print(f"❌ 测试失败: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        sys.exit(1)
