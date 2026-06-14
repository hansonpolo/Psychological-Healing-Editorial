# 工作成果保存和导出功能 - 使用说明

## 📋 功能概述

为心理疗愈编辑部应用添加了简洁的工作成果保存和导出功能，使用Gradio原生按钮组件，完全符合系统规范。

## ✨ 核心功能

### 1. **💾 保存当前工作成果**
- **触发方式**：点击聊天输入框上方的绿色"💾 保存当前工作成果"按钮
- **保存内容**：
  - 员工ID（char_id）
  - 员工姓名（char_name）
  - 岗位（role）
  - 生成时间（timestamp）
  - 最后一条AI回复内容（content）
- **存储位置**：`qingningzhi/data/works.json`
- **存储方式**：**累加追加**，绝不覆盖历史旧成果
- **文件格式**：JSON数组
- **反馈提示**：
  - ✅ 成功：`✅ 成果已永久保存`
  - ❌ 失败：`❌ 保存失败：[错误原因]`

### 2. **📥 导出为文本**
- **触发方式**：点击聊天输入框上方的蓝色"📥 导出为文本"按钮
- **导出内容**：单条成果（最后一条AI回复）
- **输出位置**：项目根目录的 `downloads/` 文件夹
- **文件格式**：纯文本 `.txt`
- **文件名格式**：`{员工id}_{时间戳}.txt`
- **示例**：`libai_20260526_230000.txt`
- **反馈提示**：
  - ✅ 成功：`✅ 导出成功：libai_20260526_230000.txt`
  - ❌ 失败：`❌ 导出失败：[错误原因]`

## 📁 文件结构

```
orange/                          ← 项目根目录
├── downloads/                   ← 新增：导出文件目录（自动创建）
│   ├── libai_20260526_230000.txt
│   ├── luxun_20260526_230100.txt
│   └── ...
│
└── qingningzhi/
    ├── app.py
    └── data/
        ├── works.json           ← 新增：成果累积存储文件
        ├── staff.json           ← 员工信息
        └── conversations/       ← 聊天记录
            ├── libai.json
            ├── luxun.json
            └── ...
```

## 🔧 技术实现

### 核心函数

#### `save_current_work(char_id)`
保存当前工作成果到 `data/works.json`

**工作流程：**
1. 验证员工是否存在
2. 查找角色详情
3. 加载对话历史，获取最后一条AI回复
4. 构建成果数据字典
5. 确保 `data/` 目录存在（仅创建data目录，不创建其他多余文件夹）
6. 读取现有成果列表（如果文件存在）
7. **累加追加**新成果到列表
8. 保存到 `works.json`

**返回值：** 成功/失败提示字符串

#### `export_current_work(char_id)`
导出当前工作成果为 `.txt` 文件

**工作流程：**
1. 验证员工是否存在
2. 查找角色详情
3. 加载对话历史，获取最后一条AI回复
4. 生成格式化的文本内容
5. 确保 `downloads/` 目录存在
6. 生成文件名（`{员工id}_{时间戳}.txt`）
7. 保存文件到 `downloads/` 目录

**返回值：** 成功/失败提示字符串（包含文件名）

### UI组件

#### 新增组件（在聊天输入框上方）
```python
with gr.Row() as work_action_buttons:
    save_work_btn = gr.Button("💾 保存当前工作成果", variant="primary", size="md")
    export_work_btn = gr.Button("📥 导出为文本", variant="secondary", size="md")

work_action_result = gr.Markdown("", visible=False)
```

**布局位置：**
```
┌─────────────────────────────────────┐
│  【聊天记录...】                     │
│                                     │
│  ### 💼 岗位专属工作                 │
│  [📝创作] [✍️自定义]                │
│                                     │
│  [💾 保存当前工作成果] [📥 导出为文本] │ ← 新增
│                                     │
│  输入消息:                           │
│  ┌─────────────────────────┐        │
│  │                         │        │
│  └─────────────────────────┘        │
│  [发送]          [清空对话]          │
└─────────────────────────────────────┘
```

### 事件处理器

```python
# 保存成果
save_work_btn.click(
    fn=save_current_work,
    inputs=[chat_staff_select],
    outputs=[work_action_result]
)
save_work_btn.click(
    fn=lambda: gr.update(visible=True),
    inputs=[],
    outputs=[work_action_result]
)

# 导出成果
export_work_btn.click(
    fn=export_current_work,
    inputs=[chat_staff_select],
    outputs=[work_action_result]
)
export_work_btn.click(
    fn=lambda: gr.update(visible=True),
    inputs=[],
    outputs=[work_action_result]
)
```

## 💡 使用流程

### 场景1：保存AI生成的诗歌

1. 选择李白（诗词编辑）
2. 点击"📝 创作疗愈诗词"按钮
3. AI生成诗歌并显示在聊天窗口
4. 点击"💾 保存当前工作成果"按钮
5. 看到提示：`✅ 成果已永久保存`
6. 成果已追加到 `qingningzhi/data/works.json`

### 场景2：导出成果为文本

1. 完成上述步骤1-3
2. 点击"📥 导出为文本"按钮
3. 看到提示：`✅ 导出成功：libai_20260526_230000.txt`
4. 文件已保存到 `orange/downloads/libai_20260526_230000.txt`
5. 可以在文件管理器中打开该文件查看

### 场景3：多次保存累积成果

1. 第一次保存：`works.json` 包含 1 条成果
2. 第二次保存：`works.json` 包含 2 条成果（**累加**）
3. 第三次保存：`works.json` 包含 3 条成果（**累加**）
4. ...以此类推，**永不覆盖**

## 📊 数据格式

### works.json 文件结构
```json
[
  {
    "char_id": "libai",
    "char_name": "李白",
    "role": "诗词编辑",
    "timestamp": "2026-05-26 23:00:00",
    "content": "【李白】\n\n明月几时有，把酒问青天...\n\n"
  },
  {
    "char_id": "luxun",
    "char_name": "鲁迅",
    "role": "散文家",
    "timestamp": "2026-05-26 23:05:00",
    "content": "【鲁迅】\n\n真正的勇士，敢于直面惨淡的人生...\n\n"
  }
]
```

### 导出的txt文件内容
```
工作成果
============================================================

员工姓名：李白
岗位：诗词编辑
生成时间：2026-05-26 23:00:00

------------------------------------------------------------
成果内容：
------------------------------------------------------------

【李白】

明月几时有，把酒问青天。
不知天上宫阙，今夕是何年。
我欲乘风归去，又恐琼楼玉宇，高处不胜寒。
起舞弄清影，何似在人间。

============================================================
```

## ✅ 符合规范要求

### 1. **全程使用Gradio原生 `.click()` 绑定**
- ✅ 保存按钮：`save_work_btn.click(fn=save_current_work, ...)`
- ✅ 导出按钮：`export_work_btn.click(fn=export_current_work, ...)`
- ✅ 无HTML onclick，无JavaScript桥接

### 2. **仅补全缺失的回调逻辑**
- ✅ 未改动任何现有页面布局
- ✅ 未改动其他功能模块
- ✅ 仅在聊天输入框上方添加两个按钮

### 3. **累加追加，绝不覆盖**
```python
# 读取现有成果
works_list = []
if os.path.exists(WORKS_FILE):
    with open(WORKS_FILE, 'r', encoding='utf-8') as f:
        works_list = json.load(f)

# 累加追加新成果
works_list.append(work_data)

# 保存
with open(WORKS_FILE, 'w', encoding='utf-8') as f:
    json.dump(works_list, f, ensure_ascii=False, indent=2)
```

### 4. **安全自动创建目录**
```python
# 只创建data目录，不创建其他多余文件夹
data_dir = os.path.dirname(WORKS_FILE)
if not os.path.exists(data_dir):
    os.makedirs(data_dir, exist_ok=True)

# 只创建downloads目录
if not os.path.exists(DOWNLOADS_DIR):
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)
```

### 5. **清晰的文字反馈**
- ✅ 成功：`✅ 成果已永久保存`
- ✅ 成功：`✅ 导出成功：libai_20260526_230000.txt`
- ❌ 失败：`❌ 保存失败：该员工不存在`
- ❌ 失败：`❌ 导出失败：暂无AI回复`

## 🔍 错误处理

### 可能的错误场景

| 错误场景 | 提示信息 |
|---------|---------|
| 未选择员工 | `❌ 保存失败：该员工不存在` |
| 找不到角色信息 | `❌ 保存失败：找不到角色信息` |
| 暂无对话记录 | `❌ 保存失败：暂无对话记录` |
| 暂无AI回复 | `❌ 保存失败：暂无AI回复` |
| 文件读写异常 | `❌ 保存失败：[具体错误信息]` |

### 异常捕获
```python
try:
    # 保存逻辑
    ...
except Exception as e:
    print(f"[保存成果] 错误: {e}")
    return f"❌ 保存失败：{str(e)}"
```

## 🎯 优势特点

1. **简洁高效** - 仅两个按钮，操作简单直观
2. **数据安全** - 累加追加，永不覆盖历史成果
3. **格式灵活** - 支持JSON（累积存储）和TXT（单条导出）两种格式
4. **反馈清晰** - 成功/失败都有明确的文字提示
5. **目录安全** - 仅自动创建必要的目录，不乱生成多余文件夹
6. **完全兼容** - 使用Gradio原生组件，符合系统规范
7. **低侵入性** - 不改动现有页面、布局、其他功能

## 📝 注意事项

### 1. 保存的是最后一条AI回复
- 每次点击"保存当前工作成果"，保存的是**当前对话中的最后一条AI回复**
- 如果需要保存特定的某条回复，请先确保它是最后一条

### 2. 导出文件的位置
- 导出文件保存在项目根目录的 `downloads/` 文件夹
- 路径：`orange/downloads/{员工id}_{时间戳}.txt`
- 可以在文件管理器中直接打开查看

### 3. works.json的维护
- `works.json` 会持续累积所有保存的成果
- 建议定期备份或清理旧成果
- 可以使用JSON编辑器查看完整内容

### 4. 时间戳格式
- 文件名时间戳：`YYYYMMDD_HHMMSS`（如：`20260526_230000`）
- 内容时间戳：`YYYY-MM-DD HH:MM:SS`（如：`2026-05-26 23:00:00`）

## 🚀 后续优化建议

- [ ] 添加成果列表查看功能
- [ ] 支持批量导出所有成果
- [ ] 添加成果搜索和筛选
- [ ] 支持按员工、岗位、时间筛选
- [ ] 添加成果统计面板
- [ ] 支持成果删除功能

---

**享受更安全、更便捷的工作成果管理体验！** 💾✨
