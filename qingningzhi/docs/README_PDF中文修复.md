# PDF中文乱码修复说明

## ❌ 问题描述

之前导出的PDF文件中，所有中文内容显示为乱码或方框。

## 🔍 问题原因

ReportLab默认使用Helvetica等西文字体，不支持中文字符。当文本包含中文时，如果没有注册中文字体，就会显示乱码。

## ✅ 解决方案

在 `export_with_reportlab()` 函数中添加中文字体注册逻辑：

### 1. **字体注册**
```python
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 尝试多个常见中文字体路径
font_paths = [
    "C:/Windows/Fonts/simhei.ttf",      # 黑体
    "C:/Windows/Fonts/simsun.ttc",       # 宋体
    "C:/Windows/Fonts/msyh.ttc",         # 微软雅黑
]

for font_path in font_paths:
    if os.path.exists(font_path):
        pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
        font_registered = True
        break
```

### 2. **样式应用**
```python
# 根据字体注册结果选择字体
font_name = 'ChineseFont' if font_registered else 'Helvetica'

# 在所有样式中使用中文字体
title_style = ParagraphStyle(
    'CustomTitle',
    fontName=font_name,  # ← 添加这一行
    fontSize=24,
    ...
)
```

## 📊 修复效果

### 修复前
```
□□□□           ← 刊名显示为方框
□□□□□□         ← 卷首语显示为方框
□□ - □□□       ← 作者和岗位显示为方框
```

### 修复后
```
心灵之旅           ← 刊名正常显示
春天来了...        ← 卷首语正常显示
李白 - 诗词编辑     ← 作者和岗位正常显示
```

## 🔧 技术细节

### 字体优先级
系统会按以下顺序尝试注册字体：
1. **黑体 (simhei.ttf)** - 清晰醒目，适合标题
2. **宋体 (simsun.ttc)** - 传统印刷字体，适合正文
3. **微软雅黑 (msyh.ttc)** - 现代屏幕字体，兼容性好

### 降级策略
如果所有字体都注册失败：
- 使用默认的 Helvetica 字体
- 打印警告信息：`[PDF导出] 警告: 未找到中文字体，PDF可能显示乱码`
- PDF仍然可以生成，但中文会显示为乱码

### 日志输出
成功时会显示：
```
[PDF导出] 成功注册字体: C:/Windows/Fonts/simhei.ttf
✅ PDF导出成功（ReportLab）：心灵之旅_2026年第1期_20260526_XXXXXX.pdf
```

失败时会显示：
```
[PDF导出] 警告: 未找到中文字体，PDF可能显示乱码
✅ PDF导出成功（ReportLab）：... （但内容是乱码）
```

## 💡 注意事项

### 1. Windows系统
- Windows通常预装了这些字体
- 字体文件位于 `C:/Windows/Fonts/`
- 无需额外安装

### 2. Linux/Mac系统
如果需要支持其他系统，可以：
- 安装中文字体包
- 修改字体路径列表
- 或使用系统字体API动态查找

### 3. 字体文件大小
- simhei.ttf: ~9MB
- simsun.ttc: ~10MB
- msyh.ttc: ~15MB
- ReportLab会嵌入字体到PDF，文件会增大

### 4. PDF文件大小
- 不含字体：~50KB
- 含中文字体：~200-500KB
- 这是正常现象

## 🚀 测试步骤

1. 进入"杂志出刊"标签页
2. 填写杂志信息
3. 点击"📦 收集所有成果"
4. 点击"📄 导出为PDF"
5. 查看控制台输出，确认字体注册成功
6. 打开生成的PDF文件，检查中文是否正常显示

## 📝 常见问题

### Q1: 为什么WeasyPrint没有乱码问题？
A: WeasyPrint使用系统的CSS渲染引擎，自动使用系统中已安装的中文字体，无需手动注册。

### Q2: 可以自定义字体吗？
A: 可以！修改 `font_paths` 列表，添加你喜欢的字体路径即可。

### Q3: 字体注册失败怎么办？
A: 
1. 检查字体文件是否存在
2. 确认路径正确（注意大小写）
3. 尝试其他字体路径
4. 或者安装缺失的字体

### Q4: PDF文件太大怎么办？
A: 
1. 使用字体子集化（需要额外配置）
2. 或者接受较大的文件大小（保证兼容性）
3. 使用PDF压缩工具后期处理

---

**中文乱码问题已修复！现在PDF可以正常显示中文内容了！** ✨
