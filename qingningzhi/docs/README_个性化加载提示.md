# 个性化加载提示功能 - 使用说明

## 📋 功能概述

为AI回复添加了个性化加载提示，替换原来的"正在输入..."文本。每个角色都有独特的加载提示，符合其身份和性格特点，提升用户体验的沉浸感。

## ✨ 核心功能

### 1. **个性化加载提示文本**
每个角色都有专属的加载提示：

| 角色 | 加载提示 |
|------|---------|
| 李白 | 李白正在举杯邀明月... |
| 苏轼 | 苏轼正在煮茶品茗... |
| 鲁迅 | 鲁迅正在伏案写作... |
| 梵高 | 梵高正在调色作画... |
| 副主编 | 副主编正在整理文件... |
| 其他角色 | 正在思考中... |

### 2. **显示位置**
- **位置**：聊天窗口顶部（loading_indicator组件）
- **样式**：纯文本Markdown显示
- **颜色**：继承全局墨绿色（#2F4F4F）
- **字体**：楷体（KaiTi）

### 3. **显示时机**
- **触发**：点击任何工作按钮或发送消息时
- **显示**：立即显示个性化加载提示
- **消失**：AI回复生成后自动消失
- **无动画**：不做打字机效果，不做任何动态效果

### 4. **工作流程**
```
用户点击按钮
    ↓
显示个性化加载提示（如"李白正在举杯邀明月..."）
    ↓
调用Ollama API生成AI回复
    ↓
AI回复完成
    ↓
加载提示自动消失，显示完整对话
```

## 🔧 技术实现

### 核心函数

#### `get_personalized_loading_tip(char_id)`
获取个性化加载提示

**参数：**
- `char_id`: 角色ID（如"libai"、"sushi"等）

**返回值：** 对应的加载提示字符串

**实现：**
```python
def get_personalized_loading_tip(char_id):
    loading_tips = {
        "libai": "李白正在举杯邀明月...",
        "sushi": "苏轼正在煮茶品茗...",
        "luxun": "鲁迅正在伏案写作...",
        "fanhua": "梵高正在调色作画...",
        "deputy_editor": "副主编正在整理文件...",
    }
    return loading_tips.get(char_id, "正在思考中...")
```

### 修改的函数

#### `send_message(char_id, user_message)`
修改返回值，增加loading_indicator作为第三个输出

**修改前：**
```python
return "", history_html
```

**修改后：**
```python
# 显示个性化加载提示
loading_tip = get_personalized_loading_tip(char_id)

# ... 生成AI回复 ...

# 返回时清空加载提示
return "", history_html, ""
```

### UI组件

```python
# Loading indicator组件（已存在）
loading_indicator = gr.Markdown("", visible=False)
```

### 事件处理器修改

#### 1. 发送消息按钮
```python
send_btn.click(
    fn=send_message, 
    inputs=[chat_staff_select, chat_input], 
    outputs=[chat_input, chat_history_html, loading_indicator]  # ← 新增第三个输出
)
```

#### 2. 工作按钮（两步触发）
```python
# 第一步：显示加载提示
create_poem_btn.click(
    fn=lambda cid: ("", "", get_personalized_loading_tip(cid)), 
    inputs=[chat_staff_select], 
    outputs=[chat_input, chat_history_html, loading_indicator]
)

# 第二步：调用send_message生成回复
create_poem_btn.click(
    fn=lambda cid: send_message(cid, handle_work_button_click(cid, "create_poem")), 
    inputs=[chat_staff_select], 
    outputs=[chat_input, chat_history_html, loading_indicator]
)
```

**工作原理：**
- Gradio支持一个按钮绑定多个click事件
- 第一个事件立即执行，显示加载提示
- 第二个事件异步执行，生成AI回复并清空加载提示

#### 3. 主题确认按钮
```python
confirm_theme_btn.click(
    fn=confirm_theme, 
    inputs=[theme_input, theme_work_type, chat_staff_select], 
    outputs=[theme_modal, chat_input, loading_indicator]
)
confirm_theme_btn.click(
    fn=lambda prompt, cid: send_message(cid, prompt) if prompt else ("", "", ""), 
    inputs=[theme_input, chat_staff_select], 
    outputs=[chat_input, chat_history_html, loading_indicator]
)
```

## 💡 使用场景

### 场景1：点击"创作诗歌"按钮（李白）
1. 选择李白作为聊天对象
2. 点击"🎨 创作诗歌"按钮
3. 聊天窗口顶部立即显示：
   ```
   李白正在举杯邀明月...
   ```
4. 等待1-3秒（Ollama生成回复）
5. AI回复完成后，加载提示消失，显示完整对话

### 场景2：点击"生成日报"按钮（副主编）
1. 选择副主编作为聊天对象
2. 点击"📊 生成今日日报"按钮
3. 聊天窗口顶部立即显示：
   ```
   副主编正在整理文件...
   ```
4. 等待2-5秒（生成日报内容较长）
5. AI回复完成后，加载提示消失，显示完整日报

### 场景3：发送自定义消息
1. 在输入框输入消息
2. 点击"发送"按钮或按Enter
3. 聊天窗口顶部立即显示对应角色的加载提示
4. AI回复完成后，加载提示消失

### 场景4：未知角色
如果角色ID不在预定义列表中：
```
正在思考中...
```

## 🎨 视觉效果

### 聊天窗口布局
```
┌─────────────────────────────────────┐
│ 👤 李白 - 诗词编辑                   │
├─────────────────────────────────────┤
│ 李白正在举杯邀明月...                │ ← 加载提示（纯文本）
├─────────────────────────────────────┤
│                                     │
│  [用户消息气泡 - 右对齐]             │
│  请写一首关于春天的诗                │
│                                     │
│  [AI消息气泡 - 左对齐]               │
│  《春夜宴从弟桃花园序》              │
│  夫天地者，万物之逆旅也...          │
│                                     │
├─────────────────────────────────────┤
│ [输入框]                    [发送]  │
└─────────────────────────────────────┘
```

### 加载提示样式
- **字体**：楷体（KaiTi）
- **颜色**：墨绿（#2F4F4F）
- **位置**：聊天历史上方
- **大小**：普通文本大小
- **无背景**：透明背景
- **无动画**：静态显示

## ✅ 符合规范要求

### 1. **替换原提示**
- ✅ 不再显示"⏳ 正在输入..."
- ✅ 改为个性化文本提示

### 2. **个性化内容**
- ✅ 李白：举杯邀明月
- ✅ 苏轼：煮茶品茗
- ✅ 鲁迅：伏案写作
- ✅ 梵高：调色作画
- ✅ 副主编：整理文件

### 3. **显示方式**
- ✅ 纯文本显示在聊天窗口顶部
- ✅ 不做打字机动画
- ✅ 不做任何动态效果

### 4. **自动消失**
- ✅ 回复生成后自动消失
- ✅ 通过返回空字符串实现

## 📊 角色映射表

| 角色ID | 角色名称 | 岗位 | 加载提示 |
|--------|---------|------|---------|
| libai | 李白 | 诗词编辑 | 李白正在举杯邀明月... |
| sushi | 苏轼 | 散文家 | 苏轼正在煮茶品茗... |
| luxun | 鲁迅 | 专栏作家 | 鲁迅正在伏案写作... |
| fanhua | 梵高 | 插图师 | 梵高正在调色作画... |
| deputy_editor | 副主编 | 副主编 | 副主编正在整理文件... |
| 其他 | 其他角色 | 其他岗位 | 正在思考中... |

## 🔍 注意事项

### 1. 添加新角色
如果需要为新角色添加个性化提示：
1. 在`get_personalized_loading_tip()`函数中添加新的键值对
2. 确保角色ID与style.json中的id一致
3. 提示文本应符合角色身份和特点

**示例：**
```python
"linhuiyin": "林徽因正在描绘建筑蓝图...",
"zhangailing": "张爱玲正在书写都市传奇...",
```

### 2. 性能影响
- 加载提示显示是即时的（毫秒级）
- 不影响AI回复生成速度
- 不增加额外的网络请求

### 3. 兼容性
- 与现有功能完全兼容
- 不影响数据持久化
- 不影响聊天历史记录

### 4. 用户体验
- 提升沉浸感：让用户感觉角色真的在"工作"
- 减少等待焦虑：明确的提示比空白更好
- 增强趣味性：每个角色都有独特的行为描述

## 🚀 后续优化建议

- [ ] 根据时间段显示不同提示（早安/午安/晚安）
- [ ] 添加更多角色的个性化提示
- [ ] 根据工作内容动态调整提示（如"李白正在构思诗句..."）
- [ ] 添加加载进度指示（百分比）
- [ ] 支持用户自定义提示文本
- [ ] 添加音效配合（可选）
- [ ] 根据角色心情调整提示语气

---

**享受个性化的AI交互体验！** ✨🎭
