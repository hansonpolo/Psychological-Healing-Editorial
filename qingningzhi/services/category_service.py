"""
栏目分类服务模块
自动为成果添加分类字段，支持手动修改
"""

import os
import json


# 栏目分类列表
CATEGORIES = [
    "诗歌",
    "散文",
    "心理疗愈",
    "艺术专栏"
]

# 分类规则（关键词匹配）
CATEGORY_RULES = {
    "诗歌": [
        "诗词", "诗", "诗歌", "韵", "吟", "赋", "词",
        "诗句", "诗篇", "诗意", "韵律"
    ],
    "散文": [
        "散文", "随笔", "记叙文", "抒情文", "小品文",
        "散文集", "散文家"
    ],
    "心理疗愈": [
        "心理", "疗愈", "治愈", "心灵", "情绪", "焦虑",
        "抑郁", "压力", "放松", "冥想", "正念", "心理咨询",
        "心理顾问", "心理治疗", "自我成长", "内心", "抚慰",
        "慰藉", "温暖", "治愈系"
    ],
    "艺术专栏": [
        "艺术", "美术", "绘画", "插画", "插图", "书法",
        "摄影", "设计", "审美", "艺术评论", "专栏",
        "艺术家", "画家", "插画师"
    ]
}


def classify_work(work):
    """
    自动判断成果的分类
    
    判断优先级：
    1. 根据岗位（诗词编辑→诗歌，散文家→散文）
    2. 根据内容格式（短行多→诗歌）
    3. 根据关键词匹配
    4. 默认散文
    
    Args:
        work: 成果字典
    
    Returns:
        分类名称（字符串）
    """
    content = work.get('content', '')
    role = work.get('role', '')
    title = ""
    
    # 从内容提取标题
    for line in content.split('\n'):
        line = line.strip()
        if line.startswith('#'):
            title = line.lstrip('#').strip()
            break
    
    # === 第1优先级：根据岗位判断 ===
    if '诗词' in role or '诗歌' in role:
        return "诗歌"
    if '散文' in role:
        return "散文"
    if '心理' in role or '顾问' in role:
        return "心理疗愈"
    if '插图' in role or '艺术' in role:
        return "艺术专栏"
    
    # === 第2优先级：根据格式判断（短行多→诗歌） ===
    lines = [l for l in content.split('\n') if l.strip()]
    if len(lines) >= 6:
        short_lines = [l for l in lines if len(l.strip()) < 25]
        if len(short_lines) / len(lines) > 0.6:
            return "诗歌"
    
    # === 第3优先级：关键词匹配得分 ===
    # 合并所有文本用于匹配
    full_text = f"{title} {role} {content}"
    
    scores = {}
    for category, keywords in CATEGORY_RULES.items():
        score = 0
        for kw in keywords:
            if kw in full_text:
                score += 1
        scores[category] = score
    
    max_score = max(scores.values()) if scores else 0
    
    if max_score > 0:
        # 诗歌和散文的得分需要高于心理疗愈才优先，否则按格式判断
        # 心理疗愈关键词容易匹配到，降低权重
        if scores.get('心理疗愈', 0) == max_score and scores.get('诗歌', 0) >= 2:
            return "诗歌"
        if scores.get('心理疗愈', 0) == max_score and scores.get('散文', 0) >= 2:
            return "散文"
        
        # 返回得分最高的分类
        for cat in CATEGORIES:
            if scores.get(cat, 0) == max_score:
                return cat
    
    # === 最后默认：散文 ===
    return "散文"


def ensure_categories(works_file_path):
    """
    确保所有成果都有 category 字段
    为旧数据自动添加默认分类（不修改文件，仅内存操作）
    
    Args:
        works_file_path: works.json 文件路径
    
    Returns:
        带有 category 字段的成果列表
    """
    if not os.path.exists(works_file_path):
        return []
    
    try:
        with open(works_file_path, 'r', encoding='utf-8') as f:
            works = json.load(f)
    except Exception as e:
        print(f"[分类服务] 读取 works.json 失败: {e}")
        return []
    
    if not isinstance(works, list):
        return []
    
    # 为没有 category 字段的成果添加分类
    for work in works:
        if 'category' not in work or not work['category']:
            work['category'] = classify_work(work)
    
    return works


def save_work_category(works_file_path, work_index, new_category):
    """
    修改指定成果的分类
    
    Args:
        works_file_path: works.json 文件路径
        work_index: 成果索引（在列表中的位置）
        new_category: 新分类名称
    
    Returns:
        (success, message)
    """
    if new_category not in CATEGORIES:
        return False, f"无效的分类：{new_category}，可选：{', '.join(CATEGORIES)}"
    
    if not os.path.exists(works_file_path):
        return False, "works.json 文件不存在"
    
    try:
        with open(works_file_path, 'r', encoding='utf-8') as f:
            works = json.load(f)
    except Exception as e:
        return False, f"读取失败：{str(e)}"
    
    if not isinstance(works, list) or work_index < 0 or work_index >= len(works):
        return False, "无效的成果索引"
    
    # 修改分类
    works[work_index]['category'] = new_category
    
    try:
        with open(works_file_path, 'w', encoding='utf-8') as f:
            json.dump(works, f, ensure_ascii=False, indent=2)
        return True, f"✅ 分类已更新为：{new_category}"
    except Exception as e:
        return False, f"保存失败：{str(e)}"


def categorize_works_by_category(works):
    """
    按栏目分类整理成果（用于杂志生成）
    
    Args:
        works: 成果列表（已带有 category 字段）
    
    Returns:
        分类字典 {category_name: [works]}
    """
    categorized = {cat: [] for cat in CATEGORIES}
    
    for work in works:
        cat = work.get('category', '散文')
        if cat not in categorized:
            cat = "散文"  # 未知分类默认归到散文
        categorized[cat].append(work)
    
    return categorized
