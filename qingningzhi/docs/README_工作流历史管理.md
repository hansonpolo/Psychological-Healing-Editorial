# 工作流历史管理功能说明

**功能版本**: v1.0  
**实现日期**: 2026-06-02  
**相关文件**: 
- `ui/workflow_history_manager.py` - 核心管理模块
- `ui/workflow_page.py` - UI展示层
- `data/workflow_meta.json` - 数据存储文件

---

## 一、功能概述

本功能为心理疗愈编辑部的成果管理工作流添加了完整的历史记录追踪系统，支持：

1. **自动初始化**：首次访问成果时自动创建workflow_history记录
2. **独立存储**：使用独立的workflow_meta.json文件，零侵入原有works.json
3. **美观展示**：详情页底部显示时间轴样式的工作履历
4. **向后兼容**：旧数据自动补充初始记录

---

## 二、技术实现

### 2.1 数据结构

**workflow_meta.json 格式**：
```json
{
  "works": {
    "work_id": {
      "status": "draft|review|illustration|layout|published",
      "workflow_history": [
        {
          "role": "author|editor|illustrator|designer|publisher",
          "action": "操作描述",
          "time": "ISO 8601 时间格式",
          "comment": "备注信息"
        }
      ]
    }
  }
}
```

**Work ID 生成规则**：
```python
work_id = f"{char_id}_{timestamp}"
# 示例: "libai_2026-05-26_23-27-21"
```

### 2.2 核心函数

#### `load_workflow_meta()`
- 加载 workflow_meta.json 文件
- 文件不存在时自动创建默认结构
- 格式错误时自动重建

#### `save_workflow_meta(meta)`
- 保存工作流元数据到文件
- 自动创建目录（如不存在）
- UTF-8 编码，美化输出

#### `generate_work_id(work)`
- 基于 char_id + timestamp 生成唯一ID
- 时间格式转换：`2026-05-26 23:27:21` → `2026-05-26_23-27-21`

#### `ensure_workflow_history(work_id, work_data, workflow_meta)`
- 检查是否已有 workflow_history
- 首次访问时自动初始化：
  ```python
  [{
      "role": "author",
      "action": "创作完成",
      "time": "ISO时间",
      "comment": ""
  }]
  ```
- 返回完整的 workflow_history 列表

#### `get_workflow_timeline(work_id)`
- 获取成果的工作履历
- 按时间倒序排列（最新的在前）
- 空记录返回空列表

#### `render_workflow_timeline(workflow_history)`
- 渲染美观的时间轴HTML
- 包含角色图标、操作描述、时间戳、备注
- 空记录显示友好提示

---

## 三、UI集成

### 3.1 工作中心页面修改

**新增组件**：
1. **成果选择器** (`work_selector`)：Dropdown下拉框，列出所有成果
2. **查看详情按钮** (`view_detail_btn`)：点击后显示选中成果的详情
3. **时间线展示区** (`detail_timeline`)：在详情页底部显示工作履历

**事件绑定**：
- `refresh_btn.click` → 刷新所有Tab和下拉选择器
- `view_detail_btn.click` → 显示选中成果的详情（含时间线）
- `close_detail_btn.click` → 关闭详情面板

### 3.2 使用流程

1. 打开"📊 工作中心"标签页
2. 点击"🔄 刷新成果列表"按钮加载所有成果
3. 从下拉框中选择要查看的成果
4. 点击"👁️ 查看详情"按钮
5. 在弹出的详情面板中查看：
   - 成果标题和基本信息
   - 当前状态徽章
   - 成果内容
   - **工作履历时间线**（新增）
6. 点击"✖️ 关闭详情"返回

---

## 四、自动初始化机制

### 4.1 触发时机

当用户在工作中心页面首次查看某个成果时：

1. 调用 `get_work_detail(index)`
2. 内部调用 `generate_work_id(work)` 生成ID
3. 调用 `ensure_workflow_history()` 检查并初始化
4. 如果无记录，自动添加"创作完成"初始记录
5. 保存到 workflow_meta.json

### 4.2 初始化示例

**旧成果（李白）**：
```json
// works.json 中的原始数据
{
  "char_id": "libai",
  "char_name": "李白",
  "timestamp": "2026-05-26 23:27:21",
  "content": "..."
}

// 首次查看后，workflow_meta.json 自动生成
{
  "works": {
    "libai_2026-05-26_23-27-21": {
      "status": "draft",
      "workflow_history": [
        {
          "role": "author",
          "action": "创作完成",
          "time": "2026-05-26T23:27:21",
          "comment": ""
        }
      ]
    }
  }
}
```

---

## 五、时间轴展示效果

### 5.1 视觉设计

- **时间轴线条**：左侧垂直灰色线条
- **节点圆点**：绿色圆形标记，带白色边框和阴影
- **卡片样式**：浅灰背景，圆角，轻微阴影
- **角色图标**：
  - ✍️ author（作者）
  - 📝 editor（编辑）
  - 🎨 illustrator（插图师）
  - 📐 designer（设计师）
  - ✅ publisher（发布者）
  - ⚙️ admin（管理员）
  - 👤 未知角色

### 5.2 信息层次

每条记录显示：
1. **第一行**：角色图标 + 操作描述（粗体） | 时间戳（右侧）
2. **第二行**（可选）：备注信息（如果有）

### 5.3 排序规则

- 按时间字段倒序排列
- 最新的操作显示在最上方
- 便于快速了解最新进展

---

## 六、数据安全与兼容性

### 6.1 零侵入原则

✅ **不修改的文件**：
- `data/works.json` - 原有成果数据完全不变
- `core/` 目录下任何文件 - 严格遵守开发规范
- 现有成果保存逻辑 - save_current_work等函数 untouched

✅ **新增的文件**：
- `ui/workflow_history_manager.py` - 独立管理模块
- `data/workflow_meta.json` - 独立存储文件

### 6.2 向后兼容

- 旧成果自动默认 `status='draft'`（内存级别）
- 旧成果首次查看时自动初始化 workflow_history
- 不影响现有杂志生成、PDF导出等功能

### 6.3 容错处理

- 文件不存在 → 自动创建默认结构
- JSON格式错误 → 自动重建并记录日志
- 时间解析失败 → 使用当前时间作为备选
- HTML渲染异常 → 提供简化版降级方案

---

## 七、测试验证

### 7.1 单元测试

运行测试脚本：
```bash
cd c:\Users\admin\Desktop\orange\qingningzhi
python tests\test_workflow_history.py
```

**测试覆盖**：
- ✅ 加载和保存功能
- ✅ Work ID生成
- ✅ workflow_history自动初始化
- ✅ 时间线获取（倒序）
- ✅ HTML渲染（含空记录处理）

### 7.2 回归测试

按照 `tests/checklist.md` 执行完整回归测试，确保：
- 人物库管理正常
- 员工招募/辞退正常
- 聊天生成正常
- 成果保存正常
- 杂志生成正常
- PDF导出正常
- **所有旧功能表现与之前完全一致**

---

## 八、未来扩展建议

### 8.1 可能的增强方向

1. **状态变更UI**：添加按钮让用户手动变更成果状态
2. **批量操作**：支持批量审核、批量发布
3. **筛选功能**：按角色、时间范围筛选工作履历
4. **导出功能**：导出工作流报告为PDF
5. **统计图表**：可视化展示各状态成果数量

### 8.2 注意事项

⚠️ **如需添加状态变更功能**：
- 必须在 `workflow_history_manager.py` 中添加新函数
- 每次状态变更都要追加一条 workflow_history 记录
- 保持零侵入原则，不修改 works.json
- 所有新功能写在新文件或现有管理模块中

---

## 九、常见问题

### Q1: 为什么看不到时间线？
A: 请确保：
1. 已点击"🔄 刷新成果列表"按钮
2. 已从下拉框选择成果
3. 已点击"👁️ 查看详情"按钮
4. 该成果已被访问过（已初始化 workflow_history）

### Q2: workflow_meta.json 可以手动编辑吗？
A: 不建议。应通过UI操作或API函数修改，避免数据不一致。

### Q3: 如果删除了 workflow_meta.json 会怎样？
A: 下次访问成果时会重新初始化，但会丢失之前的工作履历记录。建议定期备份。

### Q4: 时间线能否自定义样式？
A: 可以修改 `render_workflow_timeline()` 函数中的HTML和CSS代码。

---

## 十、维护指南

### 10.1 日常维护

- 定期检查 workflow_meta.json 文件大小
- 备份重要数据（建议每周一次）
- 监控日志中的错误信息

### 10.2 故障排查

**问题1**: 时间线不显示
- 检查 workflow_meta.json 是否存在
- 检查 work_id 是否正确生成
- 查看控制台日志是否有错误

**问题2**: 数据丢失
- 检查是否有多个进程同时写入
- 确认文件权限正确
- 从备份恢复

**问题3**: HTML渲染异常
- 检查特殊字符转义
- 验证HTML语法
- 尝试简化版降级方案

---

**文档最后更新**: 2026-06-02  
**维护人员**: 开发团队  
**技术支持**: 参见 DEVELOPMENT_RULES.md
