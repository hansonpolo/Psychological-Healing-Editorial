# PDF导出功能 - 使用说明

## 📋 功能概述

为杂志出刊功能添加了PDF导出功能，采用双保险方案确保导出成功率。主方案使用WeasyPrint，备用方案使用ReportLab，自动切换，无需人工干预。

## ✨ 核心功能

### 1. **📄 导出为PDF按钮**
- **位置**：杂志出刊标签页，与"收集所有成果"、"生成预览"、"保存草稿"并列
- **触发方式**：点击"📄 导出为PDF"按钮
- **功能**：将当前杂志内容导出为A4尺寸的PDF文件
- **存储位置**：`qingningzhi/data/pdf_exports/`
- **文件名格式**：`{刊名}_{刊期}_{时间戳}.pdf`
- **示例**：`心灵之旅_2026年第1期_20260526_230000.pdf`

### 2. **双保险方案**

#### 主方案：WeasyPrint
- **优势**：
  - 完美保留HTML样式和布局
  - 支持CSS样式（渐变背景、边框、圆角等）
  - 自动生成页眉（显示刊名）和页码
  - 高质量的PDF输出
  
- **CSS特性**：
  ```css
  @page {
      size: A4;
      margin: 2cm;
      @top-center {
          content: "心灵之旅";  /* 页眉显示刊名 */
          font-size: 10pt;
          color: #667eea;
      }
      @bottom-center {
          content: counter(page);  /* 页码 */
          font-size: 10pt;
          color: #999;
      }
  }
  ```

#### 备用方案：ReportLab
- **触发条件**：
  - WeasyPrint未安装（ImportError）
  - WeasyPrint转换失败（Exception）
  
- **特点**：
  - 纯Python实现，无需外部依赖
  - 手动构建PDF内容
  - 保留基本格式和段落结构
  - 稳定性高

- **反馈提示**：
  - 成功：`✅ PDF导出成功（ReportLab）：心灵之旅_2026年第1期_20260526_230000.pdf`

### 3. **PDF规格**
- **尺寸**：A4（210mm × 297mm）
- **页边距**：上下左右各2cm
- **页眉**：显示刊名（仅WeasyPrint方案）
- **页码**：底部居中显示页码（仅WeasyPrint方案）
- **字体**：Microsoft YaHei（微软雅黑）、SimSun（宋体）
- **字号**：
  - 标题：24pt
  - 副标题：14pt
  - 栏目 heading：18pt
  - 正文：12pt
  - 行距：1.8倍

### 4. **保留的格式和结构**
- ✅ 封面渐变背景（WeasyPrint）
- ✅ 文字颜色（紫色标题、灰色副标题）
- ✅ 边框和分隔线
- ✅ 段落间距
- ✅ 作品卡片样式
- ✅ 换行和空白
- ✅ 栏目顺序（固定）

## 📁 文件结构

```
qingningzhi/
├── app.py
├── requirements.txt              ← 包含weasyprint和reportlab依赖
└── data/
    ├── works.json
    ├── magazines/
    └── pdf_exports/               ← 新增：PDF导出目录
        ├── 心灵之旅_2026年第1期_20260526_230000.pdf
        ├── 心灵之旅_2026年第2期_20260527_100000.pdf
        └── ...
```

## 🔧 技术实现

### 核心函数

#### `export_magazine_to_pdf(mag_name, mag_issue, mag_theme, preface, categorized_works)`
主入口函数，实现双保险逻辑

**工作流程：**
1. 确保 `data/pdf_exports/` 目录存在
2. 生成文件名（含时间戳）
3. 调用 `generate_full_magazine_html()` 生成完整HTML
4. **尝试WeasyPrint方案**：
   - 导入WeasyPrint库
   - 创建CSS样式（含页眉页脚）
   - 转换HTML为PDF
   - 返回成功消息
5. **如果失败，自动切换到ReportLab**：
   - 捕获ImportError或Exception
   - 调用 `export_with_reportlab()`
   - 返回成功消息（标注使用ReportLab）

**返回值：** 成功/失败提示字符串

#### `export_with_reportlab(filepath, mag_name, mag_issue, mag_theme, preface, categorized_works)`
备用方案，使用ReportLab生成PDF

**工作流程：**
1. 导入ReportLab相关模块
2. 创建SimpleDocTemplate（A4尺寸，2cm边距）
3. 定义样式（标题、副标题、heading、正文）
4. 构建故事列表（story）：
   - 封面（刊名、刊期、主题）
   - 卷首语
   - 疗愈散文（遍历作品）
   - 诗歌专栏
   - 评论专栏
   - 艺术插图说明
5. 调用 `doc.build(story)` 生成PDF
6. 返回成功消息

**返回值：** 成功/失败提示字符串

#### `generate_full_magazine_html(mag_name, mag_issue, mag_theme, preface, categorized_works)`
生成完整的HTML内容（用于WeasyPrint转换）

**特点：**
- 包含完整的HTML5结构
- 内嵌CSS样式
- 支持分页控制（page-break-after、page-break-inside）
- 保留所有视觉样式

**返回值：** HTML字符串

### UI组件

```python
# 新增按钮
export_pdf_btn = gr.Button("📄 导出为PDF", variant="secondary", size="lg")

# 事件处理器
export_pdf_btn.click(
    fn=export_magazine_to_pdf,
    inputs=[magazine_name, magazine_issue, magazine_theme, preface_text, magazine_works_state],
    outputs=[magazine_status]
)
export_pdf_btn.click(
    fn=lambda: gr.update(visible=True),
    inputs=[],
    outputs=[magazine_status]
)
```

## 💡 使用流程

### 场景1：正常导出（WeasyPrint方案）

1. 进入"杂志出刊"标签页
2. 填写杂志信息（刊名、刊期、主题、卷首语）
3. 点击"📦 收集所有成果"
4. 点击"👁️ 生成预览"查看效果
5. 点击"📄 导出为PDF"按钮
6. 看到提示：`✅ PDF导出成功（WeasyPrint）：心灵之旅_2026年第1期_20260526_230000.pdf`
7. 打开 `qingningzhi/data/pdf_exports/` 目录查看PDF文件

### 场景2：自动切换到ReportLab

1. 完成上述步骤1-4
2. 点击"📄 导出为PDF"按钮
3. 如果WeasyPrint失败，系统自动切换
4. 看到提示：`✅ PDF导出成功（ReportLab）：心灵之旅_2026年第1期_20260526_230000.pdf`
5. PDF文件已生成，可以正常查看

### 场景3：导出失败

1. 点击"📄 导出为PDF"按钮
2. 如果两个方案都失败
3. 看到提示：`❌ PDF导出失败：[具体错误信息]`
4. 检查错误原因（通常是依赖库未安装）

## 🎨 PDF效果对比

### WeasyPrint方案
```
┌─────────────────────────────┐
│ 心灵之旅         (页眉)     │
├─────────────────────────────┤
│                             │
│     心灵之旅                │
│     （紫色渐变背景）         │
│     2026年第1期             │
│     本期主题：春天的希望     │
│                             │
├─────────────────────────────┤
│ 📖 卷首语                   │
│ ━━━━━━━━━━━━━━━━━━━━━━━    │
│ [卷首语内容...]             │
│                             │
│ 📝 疗愈散文                 │
│ ━━━━━━━━━━━━━━━━━━━━━━━    │
│ [作品卡片...]               │
│                             │
│ ...                         │
│                             │
│         1         (页码)    │
└─────────────────────────────┘
```

**特点：**
- ✅ 渐变背景
- ✅ 彩色边框
- ✅ 圆角卡片
- ✅ 自动页眉页码
- ✅ 高质量渲染

### ReportLab方案
```
┌─────────────────────────────┐
│                             │
│     心灵之旅                │
│     2026年第1期             │
│     本期主题：春天的希望     │
│                             │
├─────────────────────────────┤
│ 📖 卷首语                   │
│ [卷首语内容...]             │
│                             │
│ 📝 疗愈散文                 │
│ 1. 鲁迅 - 散文家            │
│ [作品内容...]               │
│                             │
│ ...                         │
└─────────────────────────────┘
```

**特点：**
- ✅ 基本格式保留
- ✅ 段落结构清晰
- ✅ 文字内容完整
- ❌ 无渐变背景
- ❌ 无复杂样式
- ❌ 无自动页眉页码

## 📊 依赖要求

### requirements.txt
```txt
gradio==6.14.0
weasyprint==68.1        ← 主方案依赖
reportlab==4.5.1        ← 备用方案依赖
requests==2.34.2
```

### 安装命令
```bash
pip install weasyprint reportlab
```

### WeasyPrint额外依赖（Windows）
WeasyPrint需要GTK+库，在Windows上可能需要：
1. 下载GTK+ for Windows
2. 添加到系统PATH
3. 或者使用conda安装：`conda install -c conda-forge weasyprint`

**如果WeasyPrint安装困难，系统会自动使用ReportLab方案，不影响功能使用。**

## ✅ 符合规范要求

### 1. **双保险方案**
- ✅ 主方案：WeasyPrint
- ✅ 备用方案：ReportLab
- ✅ 自动切换，无需人工干预

### 2. **PDF规格**
- ✅ A4尺寸
- ✅ 2cm页边距
- ✅ 页眉显示刊名（WeasyPrint）
- ✅ 页码自动生成（WeasyPrint）

### 3. **格式保留**
- ✅ 文字格式（颜色、字号）
- ✅ 段落结构
- ✅ 栏目顺序
- ✅ 换行和空白

### 4. **友好提示**
- ✅ 成功提示标注使用的方案
- ✅ 失败提示显示具体错误
- ✅ 自动切换时打印日志

## 🔍 注意事项

### 1. WeasyPrint安装
- Windows用户可能需要安装GTK+
- 如果安装失败，系统会自动使用ReportLab
- 建议先尝试安装，失败后再考虑ReportLab

### 2. 中文字体
- WeasyPrint：需要系统安装中文字体（微软雅黑、宋体）
- ReportLab：使用内置字体，兼容性更好

### 3. PDF文件大小
- WeasyPrint：文件较大（包含完整样式）
- ReportLab：文件较小（纯文本和基本格式）

### 4. 导出位置
- PDF文件保存在 `qingningzhi/data/pdf_exports/`
- 每次导出生成新文件（时间戳不同）
- 不会覆盖旧文件

### 5. 预览与导出的关系
- 点击"生成预览"只在浏览器显示HTML
- 点击"导出为PDF"才生成PDF文件
- 两者独立，互不影响

## 🚀 故障排查

### 问题1：WeasyPrint导入失败
**症状**：提示"WeasyPrint未安装，切换到ReportLab方案"

**解决方案**：
1. 检查是否安装：`pip list | findstr weasyprint`
2. 重新安装：`pip install weasyprint`
3. 如果仍失败，继续使用ReportLab方案（不影响使用）

### 问题2：PDF中文乱码
**症状**：PDF中中文显示为方框或乱码

**解决方案**：
1. 确保系统安装了中文字体（微软雅黑、宋体）
2. Windows系统通常已预装
3. Linux系统需要安装：`sudo apt-get install fonts-wqy-zenith`

### 问题3：PDF样式不完整
**症状**：ReportLab方案的PDF缺少渐变背景等样式

**说明**：这是正常现象，ReportLab只保留基本格式
**建议**：如需完整样式，请安装WeasyPrint

## 📝 示例输出

### 成功提示
```
✅ PDF导出成功（WeasyPrint）：心灵之旅_2026年第1期_20260526_230000.pdf
✅ PDF导出成功（ReportLab）：心灵之旅_2026年第1期_20260526_230000.pdf
```

### 失败提示
```
❌ PDF导出失败：[Errno 2] No such file or directory
❌ PDF导出失败（ReportLab）：cannot open resource
```

### 切换日志
```
[PDF导出] WeasyPrint未安装，切换到ReportLab方案
[PDF导出] WeasyPrint失败: DLL load failed，切换到ReportLab方案
```

## 🚀 后续优化建议

- [ ] 添加PDF预览功能（在Gradio中直接显示）
- [ ] 支持自定义页眉页脚内容
- [ ] 添加水印功能
- [ ] 支持批量导出多期杂志
- [ ] 添加PDF压缩选项
- [ ] 支持导出为EPUB格式
- [ ] 添加在线分享功能

---

**享受专业的PDF导出体验！** 📄✨
