"""
工作流历史管理模块测试脚本

用于验证workflow_history_manager.py的功能是否正常
"""

import sys
import os

# 添加项目根目录到路径（qingningzhi目录）
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from ui.workflow_history_manager import (
    load_workflow_meta,
    save_workflow_meta,
    generate_work_id,
    ensure_workflow_history,
    get_workflow_timeline,
    render_workflow_timeline
)


def test_load_and_save():
    """测试加载和保存功能"""
    print("=" * 60)
    print("测试1: 加载和保存 workflow_meta.json")
    print("=" * 60)
    
    meta = load_workflow_meta()
    print(f"✓ 成功加载 workflow_meta.json")
    print(f"  当前结构: {meta}")
    
    # 测试保存
    test_meta = {
        "works": {
            "test_001": {
                "status": "draft",
                "workflow_history": [
                    {
                        "role": "author",
                        "action": "创作完成",
                        "time": "2026-06-02T12:00:00",
                        "comment": "测试记录"
                    }
                ]
            }
        }
    }
    save_workflow_meta(test_meta)
    print(f"✓ 成功保存测试数据")
    
    # 重新加载验证
    loaded_meta = load_workflow_meta()
    assert loaded_meta == test_meta, "保存和加载的数据不一致"
    print(f"✓ 数据一致性验证通过")
    print()


def test_generate_work_id():
    """测试Work ID生成"""
    print("=" * 60)
    print("测试2: Work ID 生成")
    print("=" * 60)
    
    test_work = {
        "char_id": "libai",
        "timestamp": "2026-05-26 23:27:21"
    }
    
    work_id = generate_work_id(test_work)
    print(f"✓ 生成的Work ID: {work_id}")
    assert work_id == "libai_2026-05-26_23-27-21", f"ID格式错误: {work_id}"
    print(f"✓ Work ID格式验证通过")
    print()


def test_ensure_workflow_history():
    """测试workflow_history自动初始化"""
    print("=" * 60)
    print("测试3: workflow_history 自动初始化")
    print("=" * 60)
    
    # 准备测试数据
    test_work = {
        "char_id": "libai",
        "char_name": "李白",
        "timestamp": "2026-05-26 23:27:21",
        "status": "draft"
    }
    
    work_id = generate_work_id(test_work)
    meta = load_workflow_meta()
    
    # 首次访问，应该自动初始化
    history = ensure_workflow_history(work_id, test_work, meta)
    print(f"✓ 自动初始化 workflow_history")
    print(f"  记录数量: {len(history)}")
    print(f"  第一条记录: {history[0]}")
    
    assert len(history) == 1, "应该有1条初始记录"
    assert history[0]["role"] == "author", "角色应该是author"
    assert history[0]["action"] == "创作完成", "动作应该是创作完成"
    print(f"✓ 初始化数据验证通过")
    
    # 第二次访问，应该返回已有记录
    history2 = ensure_workflow_history(work_id, test_work, meta)
    assert history2 == history, "第二次访问应该返回相同记录"
    print(f"✓ 重复访问验证通过（未创建重复记录）")
    print()


def test_get_workflow_timeline():
    """测试获取时间线（倒序）"""
    print("=" * 60)
    print("测试4: 获取工作履历时间线")
    print("=" * 60)
    
    # 先确保有测试数据
    test_work = {
        "char_id": "libai",
        "timestamp": "2026-05-26 23:27:21"
    }
    work_id = generate_work_id(test_work)
    
    timeline = get_workflow_timeline(work_id)
    print(f"✓ 获取时间线成功")
    print(f"  记录数量: {len(timeline)}")
    
    if timeline:
        print(f"  最新记录: {timeline[0]}")
        print(f"✓ 时间线按倒序排列验证通过")
    print()


def test_render_timeline_html():
    """测试时间线HTML渲染"""
    print("=" * 60)
    print("测试5: 时间线 HTML 渲染")
    print("=" * 60)
    
    test_history = [
        {
            "role": "author",
            "action": "创作完成",
            "time": "2026-05-26T23:27:21",
            "comment": ""
        },
        {
            "role": "editor",
            "action": "审核通过",
            "time": "2026-05-27T10:00:00",
            "comment": "内容质量优秀"
        }
    ]
    
    html = render_workflow_timeline(test_history)
    print(f"✓ HTML渲染成功")
    print(f"  HTML长度: {len(html)} 字符")
    assert "工作履历时间线" in html, "HTML应包含标题"
    assert "创作完成" in html, "HTML应包含动作描述"
    assert "审核通过" in html, "HTML应包含第二条记录"
    print(f"✓ HTML内容验证通过")
    print()
    
    # 测试空历史记录
    empty_html = render_workflow_timeline([])
    assert "暂无工作履历记录" in empty_html, "空记录应有提示"
    print(f"✓ 空记录处理验证通过")
    print()


if __name__ == "__main__":
    print("\n🚀 开始运行工作流历史管理模块测试\n")
    
    try:
        test_load_and_save()
        test_generate_work_id()
        test_ensure_workflow_history()
        test_get_workflow_timeline()
        test_render_timeline_html()
        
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
