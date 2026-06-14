# 副主编记忆系统服务模块说明

**功能版本**: v1.0  
**实现日期**: 2026-06-02  
**相关文件**: 
- `services/editor_memory_service.py` - 核心服务模块
- `data/editor_memory.json` - 数据存储文件
- `tests/test_editor_memory_service.py` - 测试脚本

---

## 一、功能概述

副主编记忆系统是一个纯数据管理服务，用于管理副主编的工作记忆，包括：

1. **员工列表** (`staff_list`) - 记录当前编辑部员工信息
2. **今日成果** (`today_works`) - 记录今天完成的工作成果
3. **未完成成果** (`unfinished_works`) - 记录待处理的工作
4. **最近7天日报** (`recent_reports`) - 自动过滤并保留最近7天的日报

**设计原则**：
- ✅ 零侵入：不修改任何现有文件和逻辑
- ✅ 独立存储：使用独立的 editor_memory.json 文件
- ✅ 纯数据管理：不涉及任何 AI 调用
- ✅ 服务层下沉：所有逻辑在此模块完成

---

## 二、技术实现

### 2.1 数据结构

**editor_memory.json 格式**：
```json
{
  "staff_list": [
    {
      "id": "emp_001",
      "name": "员工姓名",
      "role": "岗位"
    }
  ],
  "today_works": [
    {
      "id": "work_001",
      "title": "成果标题",
      "author": "作者",
      "timestamp": "2026-06-02 14:00:00"
    }
  ],
  "unfinished_works": [
    {
      "id": "work_002",
      "title": "未完成成果",
      "status": "draft"
    }
  ],
  "recent_reports": [
    {
      "date": "2026-06-02T13:00:00",
      "content": "日报内容"
    }
  ]
}
```

### 2.2 核心函数

#### `load_memory()`
加载副主编记忆数据

**返回值**：
```python
dict: {
    "staff_list": list,
    "today_works": list,
    "unfinished_works": list,
    "recent_reports": list
}
```

**特性**：
- 文件不存在时自动初始化
- JSON格式错误时自动重建
- 确保所有必需字段存在

**示例**：
```python
from services.editor_memory_service import load_memory

memory = load_memory()
print(memory["staff_list"])  # 输出员工列表
```

---

#### `save_memory(data)`
保存记忆数据到文件

**参数**：
- `data` (dict): 要保存的记忆数据字典

**返回值**：
- `bool`: 保存是否成功

**示例**：
```python
from services.editor_memory_service import save_memory

data = {
    "staff_list": [{"id": "001", "name": "李白"}],
    "today_works": [],
    "unfinished_works": [],
    "recent_reports": []
}
success = save_memory(data)
```

---

#### `update_memory(key, value)`
更新记忆中的特定字段

**参数**：
- `key` (str): 字段名（必须是以下之一）
  - `"staff_list"`
  - `"today_works"`
  - `"unfinished_works"`
  - `"recent_reports"`
- `value` (any): 新的值

**返回值**：
- `bool`: 更新是否成功

**特性**：
- 自动验证字段名有效性
- `recent_reports` 自动过滤最近7天
- 原子操作，避免部分写入

**示例**：
```python
from services.editor_memory_service import update_memory

# 更新员工列表
new_staff = [
    {"id": "libai", "name": "李白", "role": "散文家"},
    {"id": "luxun", "name": "鲁迅", "role": "专栏作家"}
]
update_memory("staff_list", new_staff)

# 更新今日成果
works = [{"id": "w001", "title": "散文作品"}]
update_memory("today_works", works)
```

---

### 2.3 便捷函数

#### `add_staff(staff_info)`
添加员工到记忆

**参数**：
- `staff_info` (dict): 员工信息

**示例**：
```python
from services.editor_memory_service import add_staff

staff = {"id": "emp_001", "name": "苏轼", "role": "诗词编辑"}
add_staff(staff)
```

---

#### `remove_staff(staff_id)`
从记忆中移除员工

**参数**：
- `staff_id` (str): 员工ID

**示例**：
```python
from services.editor_memory_service import remove_staff

remove_staff("emp_001")
```

---

#### `add_today_work(work_info)`
添加今日成果

**参数**：
- `work_info` (dict): 成果信息

**示例**：
```python
from services.editor_memory_service import add_today_work

work = {
    "id": "work_001",
    "title": "心灵疗愈散文",
    "author": "李白",
    "timestamp": "2026-06-02 14:00:00"
}
add_today_work(work)
```

---

#### `add_unfinished_work(work_info)`
添加未完成成果

**参数**：
- `work_info` (dict): 成果信息

**示例**：
```python
from services.editor_memory_service import add_unfinished_work

work = {
    "id": "work_002",
    "title": "诗歌草稿",
    "author": "鲁迅",
    "status": "draft"
}
add_unfinished_work(work)
```

---

#### `add_daily_report(report_info)`
添加日报（自动过滤超过7天的旧报告）

**参数**：
- `report_info` (dict): 日报信息，应包含 `'date'` 字段

**特性**：
- 自动过滤超过7天的旧报告
- 仅保留最近7天的日报

**示例**：
```python
from services.editor_memory_service import add_daily_report
from datetime import datetime

report = {
    "date": datetime.now().isoformat(),
    "content": "今日工作总结..."
}
add_daily_report(report)
```

---

#### `get_memory_summary()`
获取记忆摘要

**返回值**：
```python
dict: {
    "staff_count": int,      # 员工数量
    "today_works_count": int, # 今日成果数量
    "unfinished_works_count": int, # 未完成成果数量
    "recent_reports_count": int # 最近日报数量
}
```

**示例**：
```python
from services.editor_memory_service import get_memory_summary

summary = get_memory_summary()
print(f"员工数: {summary['staff_count']}")
print(f"今日成果: {summary['today_works_count']}")
```

---

## 三、使用场景

### 3.1 副主编工作台

副主编可以使用此服务记录每日工作情况：

```python
from services.editor_memory_service import (
    load_memory,
    add_staff,
    add_today_work,
    add_daily_report
)
from datetime import datetime

# 1. 加载当前记忆
memory = load_memory()

# 2. 添加新员工
add_staff({
    "id": "vangogh",
    "name": "梵高",
    "role": "插图师"
})

# 3. 记录今日成果
add_today_work({
    "id": "work_20260602_001",
    "title": "《心灵之旅》杂志排版",
    "author": "副主编",
    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
})

# 4. 提交日报
add_daily_report({
    "date": datetime.now().isoformat(),
    "content": "今日完成了杂志排版工作，审核了3篇散文..."
})
```

### 3.2 查询工作状态

```python
from services.editor_memory_service import get_memory_summary

summary = get_memory_summary()
print(f"当前员工: {summary['staff_count']}人")
print(f"今日完成: {summary['today_works_count']}项")
print(f"待处理: {summary['unfinished_works_count']}项")
print(f"最近日报: {summary['recent_reports_count']}条")
```

### 3.3 清理过期数据

```python
from services.editor_memory_service import update_memory

# 清空今日成果（每天开始时）
update_memory("today_works", [])

# 清空未完成成果（完成任务后）
update_memory("unfinished_works", [])
```

---

## 四、数据安全与兼容性

### 4.1 零侵入原则

✅ **不修改的文件**：
- `data/works.json` - 原有成果数据完全不变
- `data/staff.json` - 员工数据完全不变
- `core/` 目录下任何文件 - 严格遵守开发规范
- 所有UI文件 - 未触碰

✅ **新增的文件**：
- `services/editor_memory_service.py` - 独立服务模块
- `data/editor_memory.json` - 独立存储文件

### 4.2 自动初始化

- 文件不存在 → 自动创建默认结构
- JSON格式错误 → 自动重建并记录日志
- 缺少字段 → 自动补充空数组
- UTF-8编码支持中文

### 4.3 容错处理

| 异常场景 | 处理策略 |
|---------|---------|
| 文件不存在 | 自动创建并初始化 |
| JSON格式错误 | 重建文件并记录日志 |
| 无效字段名 | 返回False并提示有效字段 |
| 日期解析失败 | 保留记录，不过滤 |
| 写入失败 | 返回False并记录错误 |

---

## 五、测试验证

### 5.1 单元测试

运行测试脚本：
```bash
cd c:\Users\admin\Desktop\orange\qingningzhi
python tests\test_editor_memory_service.py
```

**测试覆盖**：
- ✅ 加载和保存功能
- ✅ 更新特定字段
- ✅ 添加和移除员工
- ✅ 添加今日成果和未完成成果
- ✅ 日报自动过滤（最近7天）
- ✅ 获取记忆摘要
- ✅ 自动初始化空记忆文件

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
- **所有旧功能表现与之前完全一致**

---

## 六、注意事项

### 6.1 字段命名规范

**有效的字段名**（用于 `update_memory()`）：
- `"staff_list"` - 员工列表
- `"today_works"` - 今日成果
- `"unfinished_works"` - 未完成成果
- `"recent_reports"` - 最近7天日报

**无效的字段名**会返回 `False` 并打印错误提示。

### 6.2 日期格式

`recent_reports` 中的每条记录应包含 `date` 字段，建议使用 ISO 格式：
```python
from datetime import datetime
date_str = datetime.now().isoformat()  # "2026-06-02T13:00:00.123456"
```

### 6.3 并发访问

当前实现不支持并发写入。如果多个进程同时写入，可能导致数据丢失。建议：
- 单进程使用
- 或使用文件锁机制（未来扩展）

### 6.4 数据备份

建议定期备份 `data/editor_memory.json`：
```bash
# Windows PowerShell
Copy-Item data\editor_memory.json data\editor_memory.json.backup
```

---

## 七、未来扩展建议

### 7.1 可能的增强方向

1. **时间戳追踪**：为每次更新添加时间戳
2. **历史记录**：保留字段变更历史
3. **数据验证**：更严格的schema验证
4. **批量操作**：支持批量添加/删除
5. **查询接口**：提供高级查询功能（如按日期范围查询）
6. **导出功能**：导出记忆数据为CSV或Excel

### 7.2 与AI集成（未来）

虽然当前模块不包含AI调用，但可以为后续AI功能提供数据支持：
- AI分析今日成果趋势
- AI生成工作总结建议
- AI预测未完成成果的完成时间

---

## 八、常见问题

### Q1: 为什么我的数据没有保存？
A: 检查以下几点：
1. 确认调用了 `save_memory()` 或 `update_memory()`
2. 检查控制台是否有错误提示
3. 确认文件权限正确
4. 查看 `data/editor_memory.json` 是否存在

### Q2: recent_reports 为什么只有1条记录？
A: `add_daily_report()` 会自动过滤超过7天的旧报告。如果添加了8天前的报告，会被自动删除。

### Q3: 可以手动编辑 editor_memory.json 吗？
A: 可以，但建议通过API函数修改，避免数据格式错误。如果手动编辑，请确保：
- JSON格式正确
- 包含所有4个必需字段
- 使用UTF-8编码

### Q4: 如何清空某个字段？
A: 使用 `update_memory()` 传入空数组：
```python
update_memory("today_works", [])
```

---

## 九、维护指南

### 9.1 日常维护

- 定期检查文件大小（不应过大）
- 备份重要数据（建议每周一次）
- 监控控制台日志中的错误信息

### 9.2 故障排查

**问题1**: 加载失败
- 检查文件是否存在
- 检查JSON格式是否正确
- 查看控制台错误日志

**问题2**: 数据丢失
- 检查是否有多个进程同时写入
- 确认文件权限正确
- 从备份恢复

**问题3**: 更新失败
- 检查字段名是否正确
- 确认数据类型匹配
- 查看返回值是否为False

---

**文档最后更新**: 2026-06-02  
**维护人员**: 开发团队  
**技术支持**: 参见 DEVELOPMENT_RULES.md
