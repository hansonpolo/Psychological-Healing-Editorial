# 副主编审核功能说明

**功能版本**: v1.0  
**实现日期**: 2026-06-02  
**相关文件**: 
- `services/editor_review_service.py` - 审核服务模块
- `ui/workflow_page.py` - UI层集成（已修改）
- `data/workflow_meta.json` - 工作流元数据存储

---

## 一、功能概述

副主编审核功能为《清宁志》编辑部提供智能化的作品审核能力，包括：

1. **条件显示**：仅对 status=review 的成果显示审核按钮
2. **AI审核**：调用 Ollama AI 生成审核结果和视觉规范
3. **状态变更**：审核通过→illustration，退回修改→draft
4. **工作流记录**：自动追加审核操作到 workflow_history

**设计原则**：
- ✅ 零侵入：不修改 core/ 目录任何文件
- ✅ 独立服务：新建 editor_review_service.py 模块
- ✅ 数据隔离：所有数据写入 workflow_meta.json，不修改 works.json
- ✅ 最小改动：仅在 workflow_page.py 添加按钮和事件处理

---

## 二、技术实现

### 2.1 数据结构

**输入数据**：
```python
# 成果信息（从 works.json 读取）
work = {
    "char_name": "李白",
    "role": "散文家",
    "content": "作品内容...",
    "status": "review"  # 仅当 status=review 时显示审核按钮
}
```

**AI输出格式**：
```
审核结论：通过/不通过
视觉风格：国风治愈/梵高印象派/水墨写意
统一色调：暖黄色/冷蓝色/莫兰迪色
构图要求：留白充足/主体居中/满版构图
```

**存储结构**（workflow_meta.json）：
```json
{
  "works": {
    "libai_2026-06-02_14-00-00": {
      "status": "illustration",
      "visual_standard": {
        "style": "国风治愈",
        "color": "暖黄色",
        "composition": "留白充足"
      },
      "workflow_history": [
        {
          "role": "author",
          "action": "创作完成",
          "time": "2026-06-02T14:00:00",
          "comment": ""
        },
        {
          "role": "editor",
          "action": "审核通过+生成视觉规范",
          "time": "2026-06-02T15:30:00",
          "comment": "视觉风格: 国风治愈, 色调: 暖黄色, 构图: 留白充足"
        }
      ]
    }
  }
}
```

### 2.2 核心函数

#### `generate_review(title, author, content)`
调用 Ollama AI 生成审核结果

**参数**：
- `title`: str - 作品标题
- `author`: str - 作者
- `content`: str - 作品正文

**返回**：
```python
dict: {
    "conclusion": str,     # 审核结论（通过/不通过）
    "style": str,          # 视觉风格
    "color": str,          # 统一色调
    "composition": str,    # 构图要求
    "raw_output": str      # AI原始输出
}
```

**示例**：
```python
from services.editor_review_service import generate_review

result = generate_review("心灵的抚慰", "李白", "这是一篇优美的散文...")
if result:
    print(f"审核结论: {result['conclusion']}")
    print(f"视觉风格: {result['style']}")
```

---

#### `approve_work(work_id, visual_standard)`
审核通过处理

**参数**：
- `work_id`: str - 作品ID
- `visual_standard`: dict - 视觉规范

**返回**：bool - 是否成功

**操作流程**：
1. 加载 workflow_meta.json
2. 更新 status 为 "illustration"
3. 保存 visual_standard
4. 追加 workflow_history 记录
5. 保存文件

**示例**：
```python
from services.editor_review_service import approve_work

visual_standard = {
    "style": "国风治愈",
    "color": "暖黄色",
    "composition": "留白充足"
}

success = approve_work("libai_2026-06-02_14-00-00", visual_standard)
```

---

#### `reject_work(work_id)`
退回修改处理

**参数**：
- `work_id`: str - 作品ID

**返回**：bool - 是否成功

**操作流程**：
1. 加载 workflow_meta.json
2. 更新 status 为 "draft"
3. 追加 workflow_history 记录
4. 保存文件

**示例**：
```python
from services.editor_review_service import reject_work

success = reject_work("libai_2026-06-02_14-00-00")
```

---

### 2.3 Prompt 模板

```
你是《清宁志》副主编兼美术总监。
请审核以下作品：
标题：{title}
作者：{author}
正文：{content}

仅输出以下内容，不要多余文字：
审核结论：通过/不通过
视觉风格：国风治愈/梵高印象派/水墨写意
统一色调：暖黄色/冷蓝色/莫兰迪色
构图要求：留白充足/主体居中/满版构图
```

**特点**：
- 角色定位明确（副主编兼美术总监）
- 输出格式严格限定
- 无多余文字，便于解析

---

## 三、UI集成

### 3.1 工作中心页面修改

**新增组件**：
1. **审核按钮行** (`review_buttons_row`) - 包含两个按钮
   - ✅ 审核通过（主按钮，绿色）
   - ❌ 退回修改（停止按钮，红色）
2. **审核结果展示区** (`review_result_output`) - Markdown组件

**显示逻辑**：
- 仅当 `work.status == 'review'` 时显示审核按钮
- 审核后自动隐藏按钮（状态已变更）

**事件绑定**：
- `approve_btn.click` → `handle_approve(selected_value)`
- `reject_btn.click` → `handle_reject(selected_value)`

### 3.2 使用流程

1. 打开"📊 工作中心"标签页
2. 点击"🔄 刷新成果列表"
3. 从下拉框选择 status=review 的成果
4. 点击"👁️ 查看详情"
5. **详情页底部显示审核按钮**（仅 review 状态可见）
6. 点击 **"✅ 审核通过"** 或 **"❌ 退回修改"**
7. 等待AI生成审核结果（约10-30秒）
8. 查看审核结果和视觉规范
9. 状态自动变更，按钮自动隐藏
10. 时间线自动更新，显示审核记录

---

## 四、数据安全与兼容性

### 4.1 零侵入原则

✅ **不修改的文件**：
- `core/` 目录下任何文件 - 严格遵守禁止修改规则
- `services/ollama_service.py` - 仅调用，未修改
- `data/works.json` - 仅读取，不修改
- 所有其他UI文件 - 未触碰

✅ **修改的文件**：
- `ui/workflow_page.py` - 添加审核按钮和事件处理（+120行）

✅ **新增的文件**：
- `services/editor_review_service.py` - 独立审核服务模块

### 4.2 数据隔离

- **原成果数据**：works.json 完全不变
- **审核数据**：全部存储在 workflow_meta.json
- **状态管理**：通过 workflow_meta.json 的 status 字段
- **工作流记录**：自动追加到 workflow_history 数组

### 4.3 容错处理

| 异常场景 | 处理策略 |
|---------|---------|
| Ollama服务未启动 | 捕获异常，显示友好错误提示 |
| AI生成失败 | 返回错误信息，不崩溃 |
| workflow_meta.json写入失败 | 记录日志，返回False |
| 成果不存在 | 显示"未找到成果"提示 |
| 解析失败 | 使用默认值，保证流程继续 |

---

## 五、测试验证

### 5.1 单元测试

运行测试脚本：
```bash
cd c:\Users\admin\Desktop\orange\qingningzhi
python tests\test_editor_review_service.py
```

**测试覆盖**：
- ✅ 构建审核Prompt
- ✅ 解析AI输出（通过/不通过）
- ✅ 审核通过工作流
- ✅ 退回修改工作流
- ✅ 视觉规范保存
- ✅ 工作流记录追加

**测试结果**：所有测试通过 ✅

### 5.2 回归测试

按照 `tests/checklist.md` 执行完整回归测试，确保：
- 人物库管理正常
- 员工招募/辞退正常
- 聊天生成正常
- 成果保存正常
- 杂志生成正常
- PDF导出正常
- 工作流历史管理正常
- 日报生成正常
- 副主编记忆系统正常
- **所有旧功能表现与之前完全一致**

---

## 六、注意事项

### 6.1 Ollama服务要求

**前置条件**：
- Ollama 必须正在运行
- qwen2.5:3b 模型必须已下载

**检查命令**：
```bash
# 检查Ollama是否运行
ollama list

# 如果没有qwen2.5:3b，先下载
ollama pull qwen2.5:3b
```

### 6.2 审核时机

- **仅对 status=review 的成果显示审核按钮**
- draft、illustration、layout、published 状态的成果不显示审核按钮
- 审核通过后，按钮自动隐藏

### 6.3 视觉规范用途

视觉规范可用于后续的插图生成：
- **视觉风格**：指导AI绘图风格
- **统一色调**：保持杂志整体色彩协调
- **构图要求**：确定版面布局

### 6.4 重复审核

- 同一成果可以多次审核
- 每次审核都会追加新的 workflow_history 记录
- 最终以最新的 status 为准

---

## 七、常见问题

### Q1: 为什么看不到审核按钮？
A: 审核按钮仅在成果的 status="review" 时显示。请检查：
1. 该成果的状态是否为 review
2. 是否点击了"查看详情"按钮
3. 详情页是否正确加载

### Q2: 点击审核按钮后没有反应？
A: 检查以下几点：
1. Ollama服务是否正在运行
2. 控制台是否有错误提示
3. 网络连接是否正常
4. 等待时间是否足够（可能需要30秒）

### Q3: 审核结果不准确怎么办？
A: 可以：
1. 重新点击审核按钮，再次生成
2. 手动编辑 workflow_meta.json 中的 visual_standard
3. 调整 Prompt 模板中的选项

### Q4: 如何查看历史审核记录？
A: 在详情页底部的"工作履历时间线"中查看所有操作记录

### Q5: 能否自定义视觉规范选项？
A: 可以修改 `_build_review_prompt()` 函数中的 Prompt 模板，调整可选值

---

## 八、未来扩展建议

### 8.1 可能的增强方向

1. **批量审核**：支持一次审核多个成果
2. **审核评分**：添加1-5星评分机制
3. **审核备注**：允许副主编添加文字备注
4. **审核历史对比**：对比多次审核结果
5. **自动推荐**：根据内容自动推荐视觉风格
6. **导出审核报告**：生成PDF格式的审核报告

### 8.2 与插图生成功能集成

审核通过的视觉规范可以直接用于AI插图生成：
```python
from services.editor_review_service import get_visual_standard

visual = get_visual_standard(work_id)
if visual:
    # 调用绘图API，传入视觉规范
    generate_illustration(
        style=visual["style"],
        color=visual["color"],
        composition=visual["composition"]
    )
```

---

## 九、维护指南

### 9.1 日常维护

- 定期检查 workflow_meta.json 文件大小
- 备份重要审核数据（建议每周一次）
- 监控Ollama服务状态

### 9.2 故障排查

**问题1**: AI生成失败
- 检查Ollama服务是否运行：`ollama list`
- 检查模型是否存在：`ollama run qwen2.5:3b`
- 查看控制台错误日志

**问题2**: 状态未变更
- 检查 workflow_meta.json 是否正确保存
- 确认 work_id 是否正确
- 查看控制台日志

**问题3**: 审核按钮不显示
- 确认成果 status 是否为 "review"
- 刷新页面重新加载
- 检查 workflow_meta.json 中的 status 字段

---

**文档最后更新**: 2026-06-02  
**维护人员**: 开发团队  
**技术支持**: 参见 DEVELOPMENT_RULES.md
