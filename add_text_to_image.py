#!/usr/bin/env python3
"""
给图像添加中文文字
解决 AI 生成时中文乱码问题
"""

from PIL import Image, ImageDraw, ImageFont
import os


def add_chinese_text(
    input_image_path: str,
    text: str,
    output_path: str = None,
    font_size: int = 60,
    text_color: str = "#2c3e50",
    position: str = "bottom",
    bg_color: str = "#f9f7f1"
):
    """
    给图像添加中文文字

    Args:
        input_image_path: 输入图像路径
        text: 要添加的中文文字
        output_path: 输出路径（默认覆盖原图）
        font_size: 字体大小
        text_color: 文字颜色
        position: 文字位置 (top, bottom, center)
        bg_color: 背景颜色（用于添加文字区域）
    """
    # 打开图像
    img = Image.open(input_image_path)
    width, height = img.size

    # 尝试加载中文字体
    font = None
    font_paths = [
        # macOS 中文字体
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode MS.ttf",
        # Linux 常见中文字体
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        # Windows 中文字体
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                font = ImageFont.truetype(font_path, font_size)
                print(f"✓ 使用字体: {font_path}")
                break
            except:
                continue

    if font is None:
        print("⚠️  未找到中文字体，使用默认字体（可能无法显示中文）")
        font = ImageFont.load_default()

    # 创建绘图对象
    draw = ImageDraw.Draw(img)

    # 计算文字大小和位置
    try:
        # Pillow 10+
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    except:
        # 旧版本
        text_width, text_height = draw.textsize(text, font=font)

    # 添加背景区域（文字下方）
    padding = 20
    if position == "bottom":
        # 在底部添加一个半透明背景条
        bg_height = text_height + padding * 2
        bg_img = Image.new('RGBA', (width, bg_height), bg_color)
        bg_img.putalpha(int(0.9 * 255))  # 90% 不透明度

        # 将原图下移，在底部插入背景
        new_img = Image.new('RGB', (width, height + bg_height), bg_color)
        new_img.paste(img, (0, 0))
        img = new_img
        draw = ImageDraw.Draw(img)

        # 绘制文字
        x = (width - text_width) // 2
        y = height - bg_height + padding
        draw.text((x, y), text, font=font, fill=text_color)

    elif position == "top":
        # 在顶部添加背景
        bg_height = text_height + padding * 2
        new_img = Image.new('RGB', (width, height + bg_height), bg_color)
        new_img.paste(img, (0, bg_height))
        img = new_img
        draw = ImageDraw.Draw(img)

        x = (width - text_width) // 2
        y = padding
        draw.text((x, y), text, font=font, fill=text_color)

    else:  # center
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        draw.text((x, y), text, font=font, fill=text_color)

    # 保存
    if output_path is None:
        output_path = input_image_path.replace('.png', '_with_text.png')

    img.save(output_path)
    print(f"✓ 已保存: {output_path}")

    return output_path


# 批量处理
def batch_add_text(image_dir: str, texts: list):
    """批量给图像添加文字"""
    for filename in os.listdir(image_dir):
        if not filename.endswith('.png'):
            continue

        filepath = os.path.join(image_dir, filename)
        text = texts.pop(0) if texts else f"图像 {len(texts) + 1}"

        add_chinese_text(
            filepath,
            text,
            output_path=filepath.replace('.png', '_final.png')
        )


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("用法: python3 add_text_to_image.py <图像路径> [文字]")
        print("\n示例:")
        print('  python3 add_text_to_image.py output/nanobanana_1.png "你好世界"')
        print('  python3 add_text_to_image.py output/nanobanana_1.png "每日一签"')
        sys.exit(1)

    image_path = sys.argv[1]
    text = sys.argv[2] if len(sys.argv) > 2 else "你好世界"

    add_chinese_text(image_path, text)
