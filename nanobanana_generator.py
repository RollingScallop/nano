#!/usr/bin/env python3
"""
NanoBanana Image Generator
使用 Google Vertex AI Imagen 模型生成 nanobanana 主题图像
"""

import argparse
from typing import List
import vertexai
from vertexai.preview.vision_models import ImageGenerationModel
from PIL import Image as PIL_Image
import IPython.display
import io


def display_image(image, max_width: int = 600, max_height: int = 350) -> None:
    """在 Jupyter notebook 中显示图像"""
    pil_image = image._pil_image
    if pil_image.mode != "RGB":
        pil_image = pil_image.convert("RGB")
    image_width, image_height = pil_image.size
    if max_width < image_width or max_height < image_height:
        from PIL import ImageOps as PIL_ImageOps
        pil_image = PIL_ImageOps.contain(pil_image, (max_width, max_height))
    IPython.display.display(pil_image)


def save_image(image, filename: str) -> None:
    """保存图像到文件"""
    pil_image = image._pil_image
    if pil_image.mode != "RGB":
        pil_image = pil_image.convert("RGB")
    pil_image.save(filename)
    print(f"✓ 图像已保存到: {filename}")


def generate_nanobanana_images(
    project_id: str,
    location: str = "us-central1",
    num_images: int = 4,
    aspect_ratio: str = "1:1",
    style: str = "cute",
    custom_prompt: str = None,
    save_files: bool = True,
    output_dir: str = "./output"
) -> None:
    """
    生成 NanoBanana 主题图像

    Args:
        project_id: Google Cloud 项目 ID
        location: Vertex AI 位置
        num_images: 生成的图像数量
        aspect_ratio: 图像宽高比 (1:1, 3:4, 4:3, 16:9, 9:16)
        style: 图像风格 (cute, realistic, cartoon, artistic)，仅在未指定 custom_prompt 时使用
        custom_prompt: 自定义 prompt，如果指定则忽略 style 参数
        save_files: 是否保存到文件
        output_dir: 输出目录
    """

    # 初始化 Vertex AI
    vertexai.init(project=project_id, location=location)
    print(f"✓ 已连接到 Vertex AI (项目: {project_id}, 位置: {location})")

    # 加载模型
    model = ImageGenerationModel.from_pretrained("imagen-4.0-generate-001")
    print("✓ 模型已加载: imagen-4.0-generate-001")

    # 根据风格选择 prompt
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

    # 使用自定义 prompt 或预设风格
    if custom_prompt:
        prompt = custom_prompt
        print(f"\n🎨 使用自定义 Prompt")
    else:
        prompt = prompts.get(style, prompts["cute"])
        print(f"\n🎨 生成风格: {style}")

    print(f"📝 Prompt: {prompt[:150]}{'...' if len(prompt) > 150 else ''}")
    print(f"🖼️  数量: {num_images}, 比例: {aspect_ratio}\n")

    # 生成图像
    response = model.generate_images(
        prompt=prompt,
        number_of_images=num_images,
        aspect_ratio=aspect_ratio,
        negative_prompt="blurry, low quality, distorted, ugly, bad anatomy, "
                        "watermark, text, signature, logo",
        person_generation="allow_all",
        safety_filter_level="block_some",
        add_watermark=False,
    )

    images = response.images
    print(f"\n✓ 成功生成 {len(images)} 张图像!\n")

    # 显示和保存图像
    for i, image in enumerate(images, 1):
        # 在 notebook 中显示
        display_image(image)

        # 保存到文件
        if save_files:
            import os
            import hashlib
            os.makedirs(output_dir, exist_ok=True)

            # 生成文件名：使用风格或 prompt hash
            if custom_prompt:
                # 使用 prompt 的 hash 作为文件名的一部分，避免文件名过长或包含非法字符
                prompt_hash = hashlib.md5(custom_prompt.encode()).hexdigest()[:8]
                filename = f"{output_dir}/custom_{prompt_hash}_{i}.png"
            else:
                filename = f"{output_dir}/nanobanana_{style}_{i}.png"
            save_image(image, filename)


def main():
    parser = argparse.ArgumentParser(
        description="使用 Google Vertex AI 生成 NanoBanana 图像",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 基本使用 (预设风格)
  python nanobanana_generator.py --project-id YOUR_PROJECT_ID --style cute

  # 使用自定义 prompt
  python nanobanana_generator.py --project-id YOUR_PROJECT_ID --prompt "一只可爱的香蕉猫"

  # 自定义 prompt，指定数量和比例
  python nanobanana_generator.py --project-id YOUR_PROJECT_ID -p "nanobanana 在太空探险" -n 4 -a 16:9

  # 多语言 prompt
  python nanobanana_generator.py --project-id YOUR_PROJECT_ID -p "A tiny nanobanana wearing sunglasses at the beach"
        """
    )

    parser.add_argument(
        "--project-id",
        required=True,
        help="Google Cloud 项目 ID"
    )
    parser.add_argument(
        "--location",
        default="us-central1",
        help="Vertex AI 区域 (默认: us-central1)"
    )
    parser.add_argument(
        "--num-images",
        type=int,
        default=4,
        help="生成的图像数量 (默认: 4)"
    )
    parser.add_argument(
        "--aspect-ratio",
        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
        default="1:1",
        help="图像宽高比 (默认: 1:1)"
    )
    parser.add_argument(
        "--style",
        choices=["cute", "realistic", "cartoon", "artistic"],
        default="cute",
        help="图像风格 (默认: cute)，使用 --prompt 时此参数被忽略"
    )
    parser.add_argument(
        "--prompt", "-p",
        type=str,
        default=None,
        help="自定义 prompt，指定后将忽略 --style 参数"
    )
    parser.add_argument(
        "--output-dir",
        default="./output",
        help="输出目录 (默认: ./output)"
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="不保存图像到文件"
    )

    args = parser.parse_args()

    generate_nanobanana_images(
        project_id=args.project_id,
        location=args.location,
        num_images=args.num_images,
        aspect_ratio=args.aspect_ratio,
        style=args.style,
        custom_prompt=args.prompt,
        save_files=not args.no_save,
        output_dir=args.output_dir
    )


if __name__ == "__main__":
    main()
