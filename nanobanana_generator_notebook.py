#!/usr/bin/env python3
"""
NanoBanana Image Generator - Jupyter Notebook 友好版本
使用 Google Vertex AI Imagen 模型生成 nanobanana 主题图像

在 Jupyter 中使用:
1. 首先运行认证单元格
2. 然后运行图像生成单元格
"""

# ==================== 认证单元格 ====================
# 在 Jupyter Notebook 中运行此单元格进行认证

import os
import sys

def authenticate_vertex_ai():
    """
    在 Jupyter Notebook 中认证 Vertex AI
    """
    from google.colab import auth as colab_auth
    colab_auth.authenticate_user()

    # 设置项目
    project_id = "gen-lang-client-0206771162"
    os.environ['GOOGLE_CLOUD_PROJECT'] = project_id

    print(f"✓ 已认证，项目: {project_id}")
    return project_id


# ==================== 图像生成单元格 ====================

def generate_nanobanana(
    style: str = "cute",
    num_images: int = 4,
    aspect_ratio: str = "1:1",
    save: bool = True
):
    """
    生成 NanoBanana 图像

    参数:
        style: 风格 (cute, realistic, cartoon, artistic)
        num_images: 图像数量 (1-4)
        aspect_ratio: 比例 (1:1, 3:4, 4:3, 16:9, 9:16)
        save: 是否保存文件
    """
    import vertexai
    from vertexai.preview.vision_models import ImageGenerationModel
    import IPython.display
    from PIL import Image as PIL_Image
    from datetime import datetime
    import typing

    # 初始化
    project_id = "gen-lang-client-0206771162"
    vertexai.init(project=project_id, location="us-central1")

    # 加载模型
    model = ImageGenerationModel.from_pretrained("imagen-4.0-generate-001")

    # Prompts
    prompts = {
        "cute": "A super cute tiny nanobanana character, kawaii style, chibi, big expressive eyes, "
                "soft rounded shapes, pastel yellow and green colors, white background, "
                "high quality, adorable, 3D render, Pixar style",

        "realistic": "Photorealistic nanobanana, macro photography, tiny banana, "
                     "natural lighting, detailed texture, fresh and ripe, blurred natural background, "
                     "high resolution, professional product photography",

        "cartoon": "A fun cartoon nanobanana character, bold lines, vibrant colors, "
                   "comic book style, playful expression, dynamic pose, flat design, "
                   "simple background, colorful, fun and energetic",

        "artistic": "Artistic interpretation of a nanobanana, watercolor painting style, "
                    "soft brushstrokes, artistic composition, delicate colors, "
                    "gallery art style, elegant, creative, mixed media"
    }

    prompt = prompts.get(style, prompts["cute"])

    print(f"🎨 风格: {style}")
    print(f"📝 生成中...")

    # 生成
    images = model.generate_images(
        prompt=prompt,
        number_of_images=num_images,
        aspect_ratio=aspect_ratio,
        negative_prompt="blurry, low quality, distorted, ugly",
        person_generation="allow_all",
        safety_filter_level="block_some",
        add_watermark=False,
    )

    print(f"✓ 生成完成! 共 {len(images)} 张\n")

    # 显示和保存
    for i, img in enumerate(images, 1):
        # 显示
        pil_img = img._pil_image
        if pil_img.mode != "RGB":
            pil_img = pil_img.convert("RGB")
        IPython.display.display(pil_img)

        # 保存
        if save:
            os.makedirs("./output", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"./output/nanobanana_{style}_{timestamp}_{i}.png"
            pil_img.save(filename)
            print(f"✓ 已保存: {filename}")

    return images


# ==================== 快速使用示例 ====================

# 用法 1: 可爱风格，默认设置
# generate_nanobanana()

# 用法 2: 卡通风格，2张图片
# generate_nanobanana(style="cartoon", num_images=2)

# 用法 3: 写实风格，16:9 比例
# generate_nanobanana(style="realistic", aspect_ratio="16:9")

# 用法 4: 艺术风格
# generate_nanobanana(style="artistic")
