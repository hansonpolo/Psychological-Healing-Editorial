import requests
import json
import os
from datetime import datetime

# SD服务配置
SD_BASE_URL = "http://127.0.0.1:7860"


def get_local_sd_models():
    """
    获取本机所有可用SD大模型名称列表
    
    Returns:
        list: 模型名称列表，如 ["model1.safetensors", "model2.ckpt"]
    
    Raises:
        Exception: SD服务未启动或接口异常
    """
    try:
        response = requests.get(f"{SD_BASE_URL}/sdapi/v1/sd-models", timeout=10)
        response.raise_for_status()
        models_data = response.json()
        
        # 提取模型名称
        model_names = [model.get('model_name', '') for model in models_data if model.get('model_name')]
        
        if not model_names:
            raise Exception("未找到任何SD模型")
        
        print(f"[SD服务] 成功获取 {len(model_names)} 个模型")
        return model_names
        
    except requests.exceptions.ConnectionError:
        raise Exception("请先启动Stable Diffusion WebUI并添加--api启动参数")
    except requests.exceptions.Timeout:
        raise Exception("请先启动Stable Diffusion WebUI并添加--api启动参数")
    except Exception as e:
        raise Exception("请先启动Stable Diffusion WebUI并添加--api启动参数")


def generate_image(prompt: str, negative_prompt: str, sd_model_name: str) -> str:
    """
    生成插图
    
    Args:
        prompt: 正向提示词
        negative_prompt: 反向提示词
        sd_model_name: SD模型名称
    
    Returns:
        str: 图片相对路径，如 "data/images/20260604_231245.png"
    
    Raises:
        Exception: 生成失败或服务异常
    """
    try:
        # 固定绘图参数（全部硬编码，前端无法修改）
        payload = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "steps": 25,
            "width": 768,
            "height": 1024,
            "cfg_scale": 7,
            "sampler_name": "DPM++ 2M SDE",
            "sd_model_checkpoint": sd_model_name
        }
        
        print(f"[SD服务] 选用模型: {sd_model_name}")
        print(f"[SD服务] 正向提示词: {prompt}")
        print(f"[SD服务] 反向提示词: {negative_prompt}")
        
        # 调用SD文生图接口
        response = requests.post(
            f"{SD_BASE_URL}/sdapi/v1/txt2img",
            json=payload,
            timeout=120  # 图片生成可能需要较长时间
        )
        response.raise_for_status()
        
        result = response.json()
        
        # 获取base64编码的图片数据
        if 'images' not in result or len(result['images']) == 0:
            raise Exception("SD返回数据异常，未找到图片")
        
        import base64
        image_base64 = result['images'][0]
        
        # 创建存储目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        images_dir = os.path.join(current_dir, "..", "data", "images")
        os.makedirs(images_dir, exist_ok=True)
        
        # 生成文件名（时间戳命名）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}.png"
        filepath = os.path.join(images_dir, filename)
        
        # 解码并保存图片
        image_data = base64.b64decode(image_base64)
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        # 返回相对路径
        relative_path = f"data/images/{filename}"
        print(f"[SD服务] 图片生成成功: {relative_path}")
        
        return relative_path
        
    except requests.exceptions.ConnectionError:
        raise Exception("请先启动Stable Diffusion WebUI并添加--api启动参数")
    except requests.exceptions.Timeout:
        raise Exception("SD服务响应超时，图片生成可能需要较长时间")
    except Exception as e:
        raise Exception(f"图片生成失败: {str(e)}")


if __name__ == "__main__":
    """自测代码"""
    print("=" * 50)
    print("SD服务自测开始")
    print("=" * 50)
    
    # 测试1: 获取模型列表
    print("\n[测试1] 获取SD模型列表...")
    try:
        models = get_local_sd_models()
        print(f"✅ 成功获取 {len(models)} 个模型:")
        for i, model in enumerate(models[:5], 1):  # 只显示前5个
            print(f"  {i}. {model}")
        if len(models) > 5:
            print(f"  ... 还有 {len(models) - 5} 个模型")
    except Exception as e:
        print(f"❌ 获取模型失败: {e}")
        exit(1)
    
    # 测试2: 生成样图
    print("\n[测试2] 生成测试图片...")
    try:
        test_prompt = "Chinese ink painting,healing atmosphere,warm sunlight,traditional Chinese aesthetics,soft colors,magazine illustration,high quality"
        test_negative = "low quality,blurry,text,watermark,ugly,extra fingers,deformed,bad anatomy"
        test_model = models[0]  # 使用第一个模型
        
        print(f"  正向提示词: {test_prompt}")
        print(f"  反向提示词: {test_negative}")
        print(f"  选用模型: {test_model}")
        
        img_path = generate_image(test_prompt, test_negative, test_model)
        print(f"✅ 图片生成成功: {img_path}")
        
    except Exception as e:
        print(f"❌ 图片生成失败: {e}")
        exit(1)
    
    print("\n" + "=" * 50)
    print("SD服务自测完成")
    print("=" * 50)
