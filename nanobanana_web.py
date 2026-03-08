#!/usr/bin/env python3
"""
NanoBanana 图像生成器 - Web 界面版本
使用 Google Vertex AI Imagen 模型生成图像
支持生成后添加中文文字
"""

import os
from datetime import datetime
from flask import Flask, render_template, request, send_file, jsonify
import vertexai
from vertexai.preview.vision_models import ImageGenerationModel
from PIL import Image, ImageDraw, ImageFont
import io
import threading
import uuid

# 获取脚本所在目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'))
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# 配置
PROJECT_ID = "gen-lang-client-0206771162"
LOCATION = "us-central1"
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 初始化模型
try:
    vertexai.init(project=PROJECT_ID, location=LOCATION)
    model = ImageGenerationModel.from_pretrained("imagen-4.0-generate-001")
    MODEL_LOADED = True
except Exception as e:
    print(f"模型加载失败: {e}")
    MODEL_LOADED = False

# 预设提示词
PRESETS = {
    "cute": "A super cute tiny nanobanana character, kawaii style, chibi, big expressive eyes, soft rounded shapes, pastel yellow and green colors, white background, high quality, adorable, 3D render, Pixar style",
    "realistic": "Photorealistic nanobanana, macro photography, tiny banana, natural lighting, detailed texture, fresh and ripe, blurred natural background, high resolution, professional product photography",
    "cartoon": "A fun cartoon nanobanana character, bold lines, vibrant colors, comic book style, playful expression, dynamic pose, flat design, simple background, colorful, fun and energetic",
    "handdrawn": "一只可爱的 nanobanana，拟物化手绘风格，模拟纸张质感，拒绝工业风的直线和直角，手画的歪歪扭扭感，配色方案背景米黄色 (#f9f7f1)，文字墨水蓝 (#2c3e50)，强调色荧光笔黄 (#f1c40f)，手写体，极简留白"
}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    if not MODEL_LOADED:
        return jsonify({'success': False, 'error': '模型未加载，请检查 Google Cloud 认证'})

    data = request.json
    prompt = data.get('prompt', '').strip()
    num_images = min(int(data.get('num_images', 2)), 4)
    aspect_ratio = data.get('aspect_ratio', '1:1')

    if not prompt:
        return jsonify({'success': False, 'error': '请输入提示词'})

    try:
        # 生成图像
        response = model.generate_images(
            prompt=prompt,
            number_of_images=num_images,
            aspect_ratio=aspect_ratio,
            negative_prompt="blurry, low quality, distorted, ugly",
            person_generation="allow_all",
            safety_filter_level="block_some",
            add_watermark=False,
        )

        # 保存图像并返回路径
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        images_info = []

        # 获取图像列表
        images_list = response.images if hasattr(response, 'images') else [response]

        for i, img in enumerate(images_list, 1):
            # 获取 PIL 图像
            pil_img = None
            if hasattr(img, '_pil_image'):
                pil_img = img._pil_image
            elif hasattr(img, 'image'):
                pil_img = img.image
            elif hasattr(img, 'image_bytes'):
                pil_img = Image.open(io.BytesIO(img.image_bytes))
            elif isinstance(img, Image.Image):
                pil_img = img

            if pil_img is None:
                continue

            if pil_img.mode != "RGB":
                pil_img = pil_img.convert("RGB")

            # 保存
            filename = f"nanobanana_{timestamp}_{i}.png"
            filepath = os.path.join(OUTPUT_DIR, filename)
            pil_img.save(filepath)

            # 返回相对路径
            images_info.append({
                'filename': filename,
                'url': f'/image/{filename}'
            })

        return jsonify({
            'success': True,
            'images': images_info,
            'count': len(images_info)
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/image/<filename>')
def get_image(filename):
    """获取生成的图像"""
    filepath = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(filepath):
        return send_file(filepath, mimetype='image/png')
    return "Image not found", 404


@app.route('/presets')
def get_presets():
    """获取预设提示词"""
    return jsonify(PRESETS)


def get_chinese_font(font_size=60):
    """获取系统中文字体"""
    font_paths = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode MS.ttf",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, font_size)
            except:
                continue

    return ImageFont.load_default()


def add_chinese_text_to_image(img, text, position="bottom", text_color="#2c3e50", bg_color="#f9f7f1"):
    """给图像添加中文文字"""
    width, height = img.size
    draw = ImageDraw.Draw(img)
    font = get_chinese_font(60)

    # 计算文字大小
    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    except:
        text_width, text_height = draw.textsize(text, font=font)

    padding = 20

    if position == "bottom":
        bg_height = text_height + padding * 2
        new_img = Image.new('RGB', (width, height + bg_height), bg_color)
        new_img.paste(img, (0, 0))
        img = new_img
        draw = ImageDraw.Draw(img)

        x = (width - text_width) // 2
        y = height - bg_height + padding
        draw.text((x, y), text, font=font, fill=text_color)

    elif position == "top":
        bg_height = text_height + padding * 2
        new_img = Image.new('RGB', (width, height + bg_height), bg_color)
        new_img.paste(img, (0, bg_height))
        img = new_img
        draw = ImageDraw.Draw(img)

        x = (width - text_width) // 2
        y = padding
        draw.text((x, y), text, font=font, fill=text_color)

    return img


@app.route('/add_text', methods=['POST'])
def add_text():
    """给已生成的图像添加中文文字"""
    data = request.json
    filename = data.get('filename')
    text = data.get('text', '').strip()
    position = data.get('position', 'bottom')

    if not filename or not text:
        return jsonify({'success': False, 'error': '请提供图像文件名和文字'})

    try:
        # 读取原图
        input_path = os.path.join(OUTPUT_DIR, filename)
        if not os.path.exists(input_path):
            return jsonify({'success': False, 'error': '图像文件不存在'})

        img = Image.open(input_path)
        if img.mode != "RGB":
            img = img.convert("RGB")

        # 添加文字
        img_with_text = add_chinese_text_to_image(img, text, position)

        # 保存新文件
        name, ext = os.path.splitext(filename)
        new_filename = f"{name}_with_text{ext}"
        output_path = os.path.join(OUTPUT_DIR, new_filename)
        img_with_text.save(output_path)

        return jsonify({
            'success': True,
            'filename': new_filename,
            'url': f'/image/{new_filename}'
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    PORT = 5001
    print("\n" + "="*50)
    print("🍌 NanoBanana 图像生成器 - Web 界面")
    print("="*50)
    print(f"\n📱 请在浏览器中打开: http://127.0.0.1:{PORT}")
    print(f"📁 输出目录: {os.path.abspath(OUTPUT_DIR)}")
    print("\n按 Ctrl+C 停止服务器\n")

    # 自动打开浏览器
    import webbrowser
    import time
    def open_browser():
        time.sleep(1.5)
        webbrowser.open(f'http://127.0.0.1:{PORT}')

    thread = threading.Thread(target=open_browser)
    thread.daemon = True
    thread.start()

    app.run(host='127.0.0.1', port=PORT, debug=False)
