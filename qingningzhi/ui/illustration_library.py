"""
插图库页面模块
展示所有生成的插图，支持预览、下载、重新生成
"""

import os
import json
import gradio as gr
from datetime import datetime


def load_all_illustrations(works_file_path, images_dir):
    """
    加载所有插图数据，关联对应文章信息
    
    Args:
        works_file_path: works.json 文件路径
        images_dir: 图片目录路径
    
    Returns:
        插图列表，按生成时间倒序排列
    """
    illustrations = []
    
    # 读取所有成果数据
    works = []
    if os.path.exists(works_file_path):
        try:
            with open(works_file_path, 'r', encoding='utf-8') as f:
                works = json.load(f)
        except Exception as e:
            print(f"[插图库] 读取 works.json 失败: {e}")
    
    # 建立 image_path -> work 的映射
    work_by_image = {}
    for work in works:
        img_path = work.get('image_path', '')
        if img_path:
            work_by_image[img_path] = work
    
    # 扫描图片目录
    if os.path.exists(images_dir):
        for filename in sorted(os.listdir(images_dir), reverse=True):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                img_full_path = os.path.join(images_dir, filename)
                img_rel_path = f"data/images/{filename}"
                
                # 提取生成时间（从文件名解析，如 20260605_181628.png）
                gen_time = ""
                try:
                    name_part = os.path.splitext(filename)[0]
                    # 尝试解析 YYYYMMDD_HHMMSS 格式
                    if len(name_part) >= 15 and '_' in name_part:
                        dt = datetime.strptime(name_part[:15], "%Y%m%d_%H%M%S")
                        gen_time = dt.strftime("%Y-%m-%d %H:%M:%S")
                except Exception:
                    pass
                
                # 获取文件修改时间作为备用
                if not gen_time:
                    try:
                        mtime = os.path.getmtime(img_full_path)
                        gen_time = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
                    except Exception:
                        gen_time = "未知时间"
                
                # 查找关联的文章信息
                related_work = work_by_image.get(img_rel_path, {})
                article_title = ""
                illustrator = ""
                
                if related_work:
                    # 从内容中提取标题（第一个 ### 开头的行）
                    content = related_work.get('content', '')
                    for line in content.split('\n'):
                        line = line.strip()
                        if line.startswith('###'):
                            article_title = line.lstrip('#').strip()
                            break
                    if not article_title:
                        # 取前20字作为标题
                        article_title = content[:20] + "..." if len(content) > 20 else content
                    
                    # 插图师信息
                    ill_plan = related_work.get('illustration_plan', {})
                    illustrator = ill_plan.get('artist_name', '')
                    if not illustrator:
                        # 从 workflow_meta 或角色名推断
                        char_name = related_work.get('char_name', '')
                        role = related_work.get('role', '')
                        if '插图' in role:
                            illustrator = char_name
                        else:
                            illustrator = "国风默认"
                else:
                    article_title = "（未关联文章）"
                    illustrator = "未知"
                
                illustrations.append({
                    "filename": filename,
                    "image_path": img_full_path,
                    "image_rel_path": img_rel_path,
                    "article_title": article_title,
                    "illustrator": illustrator,
                    "gen_time": gen_time,
                    "related_work": related_work
                })
    
    return illustrations


def create_illustration_library_page():
    """
    创建插图库页面
    
    Returns:
        页面组件元组
    """
    
    with gr.Column():
        gr.Markdown("### 🎨 插图库")
        gr.Markdown("展示所有生成的插图，按生成时间倒序排列，点击可放大查看、下载或重新生成")
        
        # 状态提示
        status_md = gr.Markdown("")
        
        # 插图统计
        stats_md = gr.Markdown("")
        
        # 刷新按钮
        with gr.Row():
            refresh_btn = gr.Button("🔄 刷新插图列表", variant="primary")
        
        # 插图网格区域 - 使用 Gallery 组件
        gr.Markdown("---")
        gr.Markdown("#### 📸 插图画廊")
        
        gallery = gr.Gallery(
            label="插图列表",
            show_label=False,
            elem_id="illustration-gallery",
            columns=4,
            rows=3,
            height="auto",
            object_fit="cover",
            preview=True,
            allow_preview=True
        )
        
        # 选中的插图详情
        gr.Markdown("---")
        gr.Markdown("#### 📝 插图详情")
        
        with gr.Row():
            with gr.Column(scale=1):
                selected_image = gr.Image(
                    label="插图预览",
                    type="filepath",
                    interactive=False,
                    elem_id="selected-illustration-preview"
                )
            
            with gr.Column(scale=1):
                selected_title = gr.Textbox(
                    label="对应文章标题",
                    interactive=False
                )
                selected_illustrator = gr.Textbox(
                    label="插图师",
                    interactive=False
                )
                selected_time = gr.Textbox(
                    label="生成时间",
                    interactive=False
                )
                selected_filename = gr.Textbox(
                    label="文件名",
                    interactive=False
                )
                
                with gr.Row():
                    download_btn = gr.Button("⬇️ 下载原图", variant="primary")
                    regenerate_btn = gr.Button("🔄 重新生成", variant="secondary")
        
        # 隐藏的状态存储
        illustrations_state = gr.State([])
        selected_index_state = gr.State(-1)
        
        # --- 事件处理函数 ---
        
        def load_illustrations():
            """加载所有插图"""
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            works_file = os.path.join(current_dir, "data", "works.json")
            images_dir = os.path.join(current_dir, "data", "images")
            
            illustrations = load_all_illustrations(works_file, images_dir)
            
            # 准备 Gallery 数据：(image_path, caption) 列表
            gallery_data = []
            for ill in illustrations:
                caption = f"{ill['article_title'][:15]}...\n{ill['illustrator']}\n{ill['gen_time']}"
                gallery_data.append((ill['image_path'], caption))
            
            stats = f"📊 共 **{len(illustrations)}** 张插图"
            
            if not illustrations:
                return (
                    gallery_data,
                    illustrations,
                    stats,
                    "⚠️ 暂无生成的插图",
                    "", "", "", "",
                    -1
                )
            
            # 默认选中第一张
            first = illustrations[0]
            return (
                gallery_data,
                illustrations,
                stats,
                f"✅ 已加载 {len(illustrations)} 张插图",
                first['image_path'],
                first['article_title'],
                first['illustrator'],
                first['gen_time'],
                first['filename'],
                0
            )
        
        def on_gallery_select(evt: gr.SelectData, illustrations):
            """点击画廊中的图片时触发"""
            if not illustrations or evt.index >= len(illustrations):
                return "", "", "", "", "", -1
            
            ill = illustrations[evt.index]
            return (
                ill['image_path'],
                ill['article_title'],
                ill['illustrator'],
                ill['gen_time'],
                ill['filename'],
                evt.index
            )
        
        def on_download(selected_image_path):
            """下载原图 - 返回文件路径供 Gradio 下载"""
            if not selected_image_path or not os.path.exists(selected_image_path):
                return None
            return selected_image_path
        
        def on_regenerate(selected_index, illustrations):
            """重新生成插图（提示用户去工作流页面操作）"""
            if selected_index < 0 or selected_index >= len(illustrations):
                return "⚠️ 请先选择一张插图"
            
            ill = illustrations[selected_index]
            related_work = ill.get('related_work', {})
            
            if not related_work:
                return "⚠️ 该插图未关联文章，无法重新生成。请在「工作中心」找到对应文章后重新生成。"
            
            char_name = related_work.get('char_name', '未知')
            title = ill['article_title']
            
            return f"""
💡 **重新生成提示**

请按以下步骤重新生成该插图：

1. 切换到「工作中心」标签页
2. 找到 **{char_name}** 的作品：**{title}**
3. 点击「👁️ 查看详情」
4. 在插图区域调整参数后点击「🖼️ 生成插图」

生成完成后，新插图会自动出现在本页。
            """
        
        # --- 绑定事件 ---
        
        refresh_btn.click(
            fn=load_illustrations,
            inputs=[],
            outputs=[
                gallery,
                illustrations_state,
                stats_md,
                status_md,
                selected_image,
                selected_title,
                selected_illustrator,
                selected_time,
                selected_filename,
                selected_index_state
            ]
        )
        
        gallery.select(
            fn=on_gallery_select,
            inputs=[illustrations_state],
            outputs=[
                selected_image,
                selected_title,
                selected_illustrator,
                selected_time,
                selected_filename,
                selected_index_state
            ]
        )
        
        # 下载按钮 - 使用 gr.Download 组件（我们动态创建）
        download_file = gr.File(label="下载", visible=False)
        
        download_btn.click(
            fn=on_download,
            inputs=[selected_image],
            outputs=[download_file]
        )
        
        regenerate_btn.click(
            fn=on_regenerate,
            inputs=[selected_index_state, illustrations_state],
            outputs=[status_md]
        )
        
        # 页面加载时自动加载
        gr.on(
            triggers=[],
            fn=load_illustrations,
            inputs=[],
            outputs=[
                gallery,
                illustrations_state,
                stats_md,
                status_md,
                selected_image,
                selected_title,
                selected_illustrator,
                selected_time,
                selected_filename,
                selected_index_state
            ]
        )
    
    return (
        gallery,
        illustrations_state,
        refresh_btn,
        selected_image,
        selected_title,
        selected_illustrator,
        selected_time,
        status_md
    )
