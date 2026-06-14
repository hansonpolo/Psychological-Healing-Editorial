"""
副主编审核服务模块测试脚本

用于验证editor_review_service.py的功能是否正常
"""

import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from services.editor_review_service import (
    _build_review_prompt,
    _parse_review_output,
    approve_work,
    reject_work,
    get_visual_standard
)


def test_build_review_prompt():
    """测试构建审核Prompt"""
    print("=" * 60)
    print("测试1: 构建审核Prompt")
    print("=" * 60)
    
    title = "心灵的抚慰"
    author = "李白"
    content = "这是一篇优美的散文，讲述心灵疗愈的故事..."
    
    prompt = _build_review_prompt(title, author, content)
    
    print(f"✓ Prompt构建成功")
    print(f"  Prompt长度: {len(prompt)} 字符")
    
    # 验证关键内容
    assert "你是《清宁志》副主编兼美术总监" in prompt, "Prompt应包含角色设定"
    assert title in prompt, "Prompt应包含标题"
    assert author in prompt, "Prompt应包含作者"
    assert content[:50] in prompt, "Prompt应包含正文"
    assert "审核结论" in prompt, "Prompt应要求输出审核结论"
    assert "视觉风格" in prompt, "Prompt应要求输出视觉风格"
    assert "统一色调" in prompt, "Prompt应要求输出统一色调"
    assert "构图要求" in prompt, "Prompt应要求输出构图要求"
    
    print(f"✓ Prompt内容验证通过")
    print(f"\nPrompt预览（前300字符）:\n{prompt[:300]}...\n")
    print()


def test_parse_review_output():
    """测试解析AI输出"""
    print("=" * 60)
    print("测试2: 解析AI输出")
    print("=" * 60)
    
    # 模拟AI输出
    ai_output = """审核结论：通过
视觉风格：国风治愈
统一色调：暖黄色
构图要求：留白充足"""
    
    result = _parse_review_output(ai_output)
    
    print(f"✓ 解析成功")
    print(f"  审核结论: {result['conclusion']}")
    print(f"  视觉风格: {result['style']}")
    print(f"  统一色调: {result['color']}")
    print(f"  构图要求: {result['composition']}")
    
    # 验证解析结果
    assert result["conclusion"] == "通过", "审核结论应为'通过'"
    assert result["style"] == "国风治愈", "视觉风格应为'国风治愈'"
    assert result["color"] == "暖黄色", "统一色调应为'暖黄色'"
    assert result["composition"] == "留白充足", "构图要求应为'留白充足'"
    
    print(f"✓ 解析结果验证通过")
    print()


def test_parse_rejected_output():
    """测试解析不通过的AI输出"""
    print("=" * 60)
    print("测试3: 解析不通过的AI输出")
    print("=" * 60)
    
    # 模拟AI输出（不通过）
    ai_output = """审核结论：不通过
视觉风格：水墨写意
统一色调：冷蓝色
构图要求：主体居中"""
    
    result = _parse_review_output(ai_output)
    
    print(f"✓ 解析成功")
    print(f"  审核结论: {result['conclusion']}")
    print(f"  视觉风格: {result['style']}")
    print(f"  统一色调: {result['color']}")
    print(f"  构图要求: {result['composition']}")
    
    # 验证解析结果
    assert result["conclusion"] == "不通过", "审核结论应为'不通过'"
    assert result["style"] == "水墨写意", "视觉风格应为'水墨写意'"
    assert result["color"] == "冷蓝色", "统一色调应为'冷蓝色'"
    assert result["composition"] == "主体居中", "构图要求应为'主体居中'"
    
    print(f"✓ 解析结果验证通过")
    print()


def test_approve_and_reject_workflow():
    """测试审核通过和退回修改的工作流"""
    print("=" * 60)
    print("测试4: 审核工作流（需要workflow_meta.json）")
    print("=" * 60)
    
    import shutil
    from datetime import datetime
    
    # 备份原文件
    meta_file = os.path.join(project_root, "data", "workflow_meta.json")
    backup_file = meta_file + ".backup"
    
    if os.path.exists(meta_file):
        shutil.copy2(meta_file, backup_file)
    
    try:
        # 测试审核通过
        work_id = f"test_work_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        visual_standard = {
            "style": "国风治愈",
            "color": "暖黄色",
            "composition": "留白充足"
        }
        
        success = approve_work(work_id, visual_standard)
        assert success, "审核通过应该成功"
        print(f"✓ 审核通过成功")
        
        # 验证状态变更
        stored_standard = get_visual_standard(work_id)
        assert stored_standard is not None, "应该能获取到视觉规范"
        assert stored_standard["style"] == "国风治愈", "视觉风格应匹配"
        print(f"✓ 视觉规范保存成功")
        
        # 测试退回修改
        success = reject_work(work_id)
        assert success, "退回修改应该成功"
        print(f"✓ 退回修改成功")
        
        # 验证工作流记录
        from ui.workflow_history_manager import load_workflow_meta, generate_work_id
        
        meta = load_workflow_meta()
        if work_id in meta.get("works", {}):
            history = meta["works"][work_id].get("workflow_history", [])
            assert len(history) >= 2, "应该有至少2条工作流记录"
            print(f"✓ 工作流记录正确（共{len(history)}条）")
            
            # 验证最后一条是退回修改
            last_record = history[-1]
            assert last_record["action"] == "退回修改", "最后一条应该是退回修改"
            print(f"✓ 工作流记录内容正确")
        
    finally:
        # 恢复原文件
        if os.path.exists(backup_file):
            shutil.move(backup_file, meta_file)
            print(f"✓ 已恢复原文件")
    
    print()


if __name__ == "__main__":
    print("\n🚀 开始运行副主编审核服务模块测试\n")
    
    try:
        test_build_review_prompt()
        test_parse_review_output()
        test_parse_rejected_output()
        test_approve_and_reject_workflow()
        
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
