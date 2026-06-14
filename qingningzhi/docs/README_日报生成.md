# 日报生成功能说明

**功能版本**: v1.0  
**实现日期**: 2026-06-02  
**相关文件**: 
- `services/daily_report_generator.py` - 日报生成服务模块
- `ui/workflow_page.py` - UI层集成（已修改）
- `data/reports/YYYY-MM-DD.md` - 每日日报文件

---

## 一、功能概述

日报生成功能为《心灵之旅》编辑部提供自动化的今日工作报告生成能力，包括：

1. **数据读取**：从 staff.json 和 works.json 自动读取员工和成果数据
2. **AI生成**：调用 Ollama AI 生成符合格式的日报内容
3. **文件保存**：自动保存到 data/reports/YYYY-MM-DD.md
4. **UI展示**：在工作中心页面显示生成的日报

**设计原则**：
- ✅ 零侵入：不修改 core/ 目录任何文件
- ✅ 独立服务：新建 daily_report_generator.py 模块
- ✅ 复用现有：调用 ollama_service.call_ollama()，不修改其代码
- ✅ 最小改动：仅在 workflow_page.py 添加按钮和事件处理

---

## 二、技术实现

### 2.1 数据结构

**输入数据**：
```python
# 员工列表（从 staff.json 读取）
staff_list = [
    {
        "name": "李白",
        "role": "散文家",
        "recruit_time": ""
    }
]

# 今日成果（从 works.json 筛选今天 timestamp 的成果）
works_list = [
    {
        "author": "李白",
        "role": "散文家",
        "content_preview": "这是一篇优美的散文..."
    }
]
```

**输出文件**：
```markdown
# 编辑部今日日报

## 工作概况
[AI生成的工作总结]

## 员工状态点评
[AI生成的员工点评]

## 待完成事项
[AI生成的待办事项]

## 副主编建议
[AI生成的管理建议]

## 今日寄语
[AI生成的心灵寄语]
```

### 2.2 核心函数

#### `generate_daily_report()`
生成今日日报

**返回值**：
```python
tuple: (
    success: bool,      # 是否成功
    report_content: str, # 日报内容
    file_path: str       # 文件路径
)
```

**流程**：
1. 加载员工列表（_load_staff_list）
2. 加载今日成果（_load_today_works）
3. 构建 Prompt（_build_prompt）
4. 调用 Ollama AI（call_ollama）
5. 保存文件（_save_report）

**示例**：
```python
from services.daily_report_generator import generate_daily_report

success, content, file_path = generate_daily_report()
if success:
    print(f"日报已保存到: {file_path}")
else:
    print(f"生成失败: {content}")
```

---

#### `_build_prompt(staff_list, works_list)`
构建日报生成 Prompt

**参数**：
- `staff_list`: list - 员工列表
- `works_list`: list - 今日成果列表

**返回**：str - 完整的 Prompt

**Prompt模板**：
```
你是《心灵之旅》副主编，语气正式温和专业。

编辑部成员：
1. 李白 - 散文家
2. 鲁迅 - 专栏作家

今日成果：
1. 李白 (散文家): 这是一篇优美的散文...

请根据以上信息生成一份编辑部今日日报，格式如下：
# 编辑部今日日报
## 工作概况
## 员工状态点评
## 待完成事项
## 副主编建议
## 今日寄语
```

---

#### `_save_report(content)`
保存日报到文件

**参数**：
- `content`: str - 日报内容

**返回**：str - 文件路径，失败返回空字符串

**文件路径**：`data/reports/YYYY-MM-DD.md`

---

### 2.3 便捷函数

#### `has_today_report()`
检查今日是否已生成日报

**返回**：bool - 是否存在

**示例**：
```python
from services.daily_report_generator import has_today_report

if has_today_report():
    print("今日已生成日报")
else:
    print("今日尚未生成日报")
```

---

#### `get_today_report_path()`
获取今日日报文件路径

**返回**：str - 文件路径

---

## 三、UI集成

### 3.1 工作中心页面修改

**新增组件**：
1. **生成日报按钮** (`generate_report_btn`) - 主按钮，点击生成日报
2. **刷新日报按钮** (`refresh_report_btn`) - 次要按钮，刷新显示已有日报
3. **日报展示区** (`report_output`) - Markdown组件，显示生成的日报

**事件绑定**：
- `generate_report_btn.click` → `generate_report_handler()`
- `refresh_report_btn.click` → `refresh_report_handler()`

### 3.2 使用流程

1. 打开"📊 工作中心"标签页
2. 滚动到页面底部
3. 点击 **"📝 生成今日日报"** 按钮
4. 等待AI生成（约10-30秒）
5. 日报显示在下方区域
6. 同时保存到 `data/reports/YYYY-MM-DD.md`
7. 如需重新查看，点击 **"🔄 刷新日报"** 按钮

---

## 四、数据安全与兼容性

### 4.1 零侵入原则

✅ **不修改的文件**：
- `core/` 目录下任何文件 - 严格遵守禁止修改规则
- `services/ollama_service.py` - 仅调用，未修改
- `data/staff.json` - 仅读取，未修改
- `data/works.json` - 仅读取，未修改
- 所有其他UI文件 - 未触碰

✅ **新增的文件**：
- `services/daily_report_generator.py` - 独立服务模块
- `data/reports/` - 日报存储目录
- `data/reports/YYYY-MM-DD.md` - 每日日报文件

### 4.2 容错处理

| 异常场景 | 处理策略 |
|---------|---------|
| Ollama服务未启动 | 捕获异常，显示友好错误提示 |
| AI生成失败 | 返回错误信息，不崩溃 |
| 文件写入失败 | 记录日志，返回失败提示 |
| 员工/成果数据为空 | 显示提示信息，不生成空日报 |
| 网络超时 | 设置60秒超时，提供超时提示 |

---

## 五、测试验证

### 5.1 单元测试

运行测试脚本：
```bash
cd c:\Users\admin\Desktop\orange\qingningzhi
python tests\test_daily_report_generator.py
```

**测试覆盖**：
- ✅ 加载员工列表
- ✅ 加载今日成果
- ✅ 构建Prompt
- ✅ 日报文件路径
- ✅ 检查今日是否已生成日报
- ✅ 空数据处理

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

### 6.2 生成时间

- 首次生成：约10-30秒（取决于AI响应速度）
- 同一天多次生成：会覆盖之前的文件

### 6.3 文件格式

- 文件扩展名：`.md`（Markdown格式）
- 编码：UTF-8
- 命名：`YYYY-MM-DD.md`（如 `2026-06-02.md`）

### 6.4 重复生成

同一天多次点击"生成今日日报"按钮：
- ✅ 允许重复生成
- ⚠️ 会覆盖之前的文件
- 💡 建议每天只生成一次

---

## 七、常见问题

### Q1: 点击按钮后没有反应？
A: 检查以下几点：
1. Ollama服务是否正在运行
2. 控制台是否有错误提示
3. 网络连接是否正常
4. 等待时间是否足够（可能需要30秒）

### Q2: 生成的日报内容为空？
A: 可能原因：
1. 没有已招募员工
2. 今天没有保存任何成果
3. AI调用失败

**解决方法**：
- 先在作家艺术家库招募一些员工
- 在聊天工作区生成并保存一些成果
- 检查Ollama服务状态

### Q3: 如何查看历史日报？
A: 直接打开 `data/reports/` 目录，按日期查找对应的 `.md` 文件

### Q4: 可以自定义日报格式吗？
A: 可以修改 `_build_prompt()` 函数中的Prompt模板，调整格式要求

---

## 八、未来扩展建议

### 8.1 可能的增强方向

1. **定时生成**：每天固定时间自动生成日报
2. **邮件发送**：将日报发送到指定邮箱
3. **多格式导出**：支持导出为PDF、HTML等格式
4. **历史对比**：对比多日日报，生成趋势分析
5. **手动编辑**：允许副主编在生成后手动修改日报
6. **模板定制**：提供多种日报模板供选择

### 8.2 与副主编记忆系统集成

可以将生成的日报自动保存到副主编记忆系统：
```python
from services.daily_report_generator import generate_daily_report
from services.editor_memory_service import add_daily_report

success, content, file_path = generate_daily_report()
if success:
    add_daily_report({
        "date": datetime.now().isoformat(),
        "content": content[:200] + "..."  # 摘要
    })
```

---

## 九、维护指南

### 9.1 日常维护

- 定期检查 `data/reports/` 目录大小
- 备份重要日报（建议每周一次）
- 监控Ollama服务状态

### 9.2 故障排查

**问题1**: AI生成失败
- 检查Ollama服务是否运行：`ollama list`
- 检查模型是否存在：`ollama run qwen2.5:3b`
- 查看控制台错误日志

**问题2**: 文件保存失败
- 检查目录权限
- 确认磁盘空间充足
- 查看错误日志

**问题3**: 数据加载失败
- 检查 staff.json 和 works.json 格式
- 确认文件存在且可读
- 验证JSON语法正确性

---

**文档最后更新**: 2026-06-02  
**维护人员**: 开发团队  
**技术支持**: 参见 DEVELOPMENT_RULES.md
