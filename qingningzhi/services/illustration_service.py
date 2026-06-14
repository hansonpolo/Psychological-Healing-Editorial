"""
插图方案服务模块
负责生成、解析和保存插图设计方案数据
"""

import os
import json
from datetime import datetime
from services.ollama_service import call_ollama

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKFLOW_META_FILE = os.path.join(CURRENT_DIR, "..", "data", "workflow_meta.json")

ARTIST_STYLE_MAP = {
    "梵高": "梵高印象派，用浓烈色彩与动感线条表达情感",
    "齐白石": "齐白石风格，注重意境、留白与水墨质感，构图简洁有力",
    "国风默认": "国风插画风格，兼顾古典与现代，柔和雅致，讲求诗意美感"
}


def _load_workflow_meta():
    if not os.path.exists(WORKFLOW_META_FILE):
        return {"works": {}}

    try:
        with open(WORKFLOW_META_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not isinstance(data, dict) or 'works' not in data:
                return {"works": {}}
            return data
    except Exception as e:
        print(f"[插图服务] 无法加载 workflow_meta.json: {e}")
        return {"works": {}}


def _save_workflow_meta(meta):
    try:
        os.makedirs(os.path.dirname(WORKFLOW_META_FILE), exist_ok=True)
        with open(WORKFLOW_META_FILE, 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"[插图服务] 无法保存 workflow_meta.json: {e}")
        return False


def build_illustration_prompt(artist_name, artist_style, visual_standard, content):
    return f"""你是 {artist_name}，世界著名插画师。
你的个人风格：{artist_style}
本期统一视觉规范：{visual_standard}
文章内容：{content}

请根据以上内容生成插图设计方案，直接输出以下六项内容，不要输出其他说明文字：
1. 插图主题
2. 构图设计（含元素位置）
3. 色彩方案（具体色值）
4. 光影设计
5. 最终 Stable Diffusion Prompt
6. Negative Prompt
"""


def _parse_illustration_output(raw_output):
    """解析AI输出的插图方案"""
    if not raw_output:
        return {
            "theme": "",
            "composition": "",
            "color": "",
            "light": "",
            "sd_prompt": "",
            "negative_prompt": "",
            "raw_output": raw_output
        }

    sections = {
        "theme": ["插图主题", "主题", "画面主题"],
        "composition": ["构图设计", "构图", "画面构图", "布局"],
        "color": ["色彩方案", "色彩", "色调", "配色"],
        "light": ["光影设计", "光影", "光线", "光照", "光影效果", "照明", "灯光", "明暗", "亮度"],
        "sd_prompt": ["Stable Diffusion Prompt", "正向提示词", "SD提示词", "提示词"],
        "negative_prompt": ["Negative Prompt", "反向提示词", "负向提示词"]
    }

    result = {key: "" for key in sections}
    result["raw_output"] = raw_output

    print(f"[DEBUG] 开始解析插图方案，原始输出长度: {len(raw_output)}")

    current_key = None
    matched_keys = set()  # 记录已匹配的字段，防止重复覆盖
    
    for line in raw_output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        # 检查标题行（使用更宽松的匹配）
        found = False
        for key, heads in sections.items():
            # 如果该字段已经匹配过，跳过
            if key in matched_keys:
                continue
                
            for head in heads:
                # 增强的标题行识别：要求关键词在行首或紧跟序号/标记
                # 支持格式："1. 主题："、"主题："、"- 主题："、"**主题**："
                is_title = False
                
                # 情况1：关键词在行首
                if stripped.startswith(head):
                    is_title = True
                # 情况2：关键词前有常见标记（序号、列表符、加粗）
                elif any(stripped.startswith(prefix + head) for prefix in ["1.", "2.", "3.", "4.", "5.", "-", "*", "**", "●", "○"]):
                    is_title = True
                # 情况3：关键词前有空白+标记
                elif any(f" {prefix}{head}" in stripped for prefix in ["1.", "2.", "3.", "-", "*", "**"]):
                    is_title = True
                
                if is_title and head in stripped:
                    # 提取冒号后的内容
                    if '：' in stripped:
                        content_part = stripped.split('：', 1)[1].strip()
                    elif ':' in stripped:
                        content_part = stripped.split(':', 1)[1].strip()
                    else:
                        content_part = ""
                    
                    result[key] = content_part
                    current_key = key
                    matched_keys.add(key)  # 标记该字段已匹配
                    found = True
                    print(f"[DEBUG] 识别到字段 '{key}' (匹配关键词: '{head}', 内容长度: {len(content_part)})")
                    break
            if found:
                break

        if found:
            continue

        # 追加多行内容
        if current_key:
            if result[current_key]:
                result[current_key] += "\n" + stripped
            else:
                result[current_key] = stripped

    # 验证关键字段
    print(f"[DEBUG] 解析结果:")
    for key, value in result.items():
        if key != "raw_output":
            preview = value[:50] + "..." if len(value) > 50 else value
            status = "✅" if value else "❌"
            print(f"[DEBUG]   {status} {key}: {preview}")
    
    return result


def generate_illustration_plan(artist_name, visual_standard, content):
    artist_style = ARTIST_STYLE_MAP.get(artist_name, "国风插画风格，兼顾古典与现代，柔和雅致")
    prompt = build_illustration_prompt(artist_name, artist_style, visual_standard, content)

    system_prompt = "你是插图师，负责根据文章和视觉规范输出完整的插图设计方案。"
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ]

    raw_output = call_ollama(model="qwen2.5:3b", messages=messages)
    if not raw_output:
        return None

    plan = _parse_illustration_output(raw_output)
    plan["artist_name"] = artist_name
    plan["visual_standard"] = visual_standard
    return plan


def get_illustration_plan(work_id):
    meta = _load_workflow_meta()
    work_meta = meta.get("works", {}).get(work_id, {})
    return {
        "artist_name": work_meta.get("illustration_artist", "国风默认"),
        "theme": work_meta.get("illustration_plan", {}).get("theme", ""),
        "composition": work_meta.get("illustration_plan", {}).get("composition", ""),
        "color": work_meta.get("illustration_plan", {}).get("color", ""),
        "light": work_meta.get("illustration_plan", {}).get("light", ""),
        "sd_prompt": work_meta.get("illustration_plan", {}).get("sd_prompt", ""),
        "negative_prompt": work_meta.get("illustration_plan", {}).get("negative_prompt", ""),
    }


def save_illustration_plan(work_id, artist_name, plan_data, comment=""):
    if not plan_data:
        print(f"[插图方案] 保存失败: plan_data为空")
        return False

    print(f"[插图方案] 开始保存: work_id={work_id}, artist={artist_name}")
    
    meta = _load_workflow_meta()
    if "works" not in meta:
        meta["works"] = {}

    if work_id not in meta["works"]:
        meta["works"][work_id] = {"status": "illustration", "workflow_history": []}

    work_meta = meta["works"][work_id]
    work_meta["illustration_artist"] = artist_name
    work_meta["illustration_plan"] = {
        "theme": plan_data.get("theme", ""),
        "composition": plan_data.get("composition", ""),
        "color": plan_data.get("color", ""),
        "light": plan_data.get("light", ""),
        "sd_prompt": plan_data.get("sd_prompt", ""),
        "negative_prompt": plan_data.get("negative_prompt", "")
    }

    action = "生成设计方案" if not work_meta.get("illustration_plan") else "更新插图方案"
    if plan_data.get("raw_output"):
        comment = comment or "生成插图设计方案"
    else:
        comment = comment or "手动保存插图方案"

    now = datetime.now().isoformat()
    if "workflow_history" not in work_meta:
        work_meta["workflow_history"] = []

    work_meta["workflow_history"].append({
        "role": "illustrator",
        "action": action,
        "time": now,
        "comment": comment
    })

    meta["works"][work_id] = work_meta
    
    # === 新增：同步更新 works.json ===
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    works_file = os.path.join(current_dir, "..", "data", "works.json")
    
    if os.path.exists(works_file):
        try:
            with open(works_file, 'r', encoding='utf-8') as f:
                works = json.load(f)
            
            for work in works:
                work_id_from_work = f"{work['char_id']}_{work['timestamp'].replace(' ', '_').replace(':', '-')}"
                if work_id_from_work == work_id:
                    # 将 illustration_plan 数据写入 works.json
                    work['illustration_plan'] = work_meta["illustration_plan"]
                    print(f"[插图方案] 已同步更新 works.json: {work.get('char_name', '未知')}")
                    break
            
            with open(works_file, 'w', encoding='utf-8') as f:
                json.dump(works, f, ensure_ascii=False, indent=2)
            print(f"[插图方案] works.json 保存成功")
        except Exception as e:
            print(f"[插图方案] 警告: 同步更新 works.json 失败: {e}")
            import traceback
            traceback.print_exc()
    # === works.json 同步更新结束 ===
    
    success = _save_workflow_meta(meta)
    if success:
        print(f"[插图方案] 保存成功: work_id={work_id}")
    else:
        print(f"[插图方案] 保存失败: _save_workflow_meta返回False")
    
    return success
