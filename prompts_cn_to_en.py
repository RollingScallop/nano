#!/usr/bin/env python3
"""
Prompt 中英文转换建议
"""

# 中文常用词汇翻译对照表
TRANSLATIONS = {
    # 风格
    "手绘风格": "hand-drawn sketch style, pencil drawing, artistic, paper texture",
    "可爱风格": "cute, kawaii, adorable, chibi style",
    "写实风格": "photorealistic, realistic photography, high detail",
    "卡通风格": "cartoon style, comic book, vibrant colors, bold lines",

    # 质感
    "纸张质感": "paper texture, sketch paper, handmade paper feel",
    "粗糙质感": "rough texture, grainy texture",
    "光滑质感": "smooth, glossy, polished",

    # 颜色
    "米黄色": "cream color, beige, warm white",
    "墨水蓝": "ink blue, dark blue gray",
    "荧光笔黄": "highlighter yellow, bright yellow",
    "批改红": "correction red, teacher's pen red",

    # 形容词
    "歪歪扭扭": "wobbly, hand-drawn imperfection, irregular",
    "极简留白": "minimalist, negative space, clean composition",
    "工业风": "avoid perfect lines, no rigid shapes",
}

# 常用 prompt 模板
PROMPTS_TEMPLATES = {
    "daily_card": {
        "zh": "每日一签卡片，{theme}，手绘风格，纸张质感",
        "en": "Daily inspiration card featuring {theme}, hand-drawn sketch style, paper texture, minimalist",
        "text": None  # 不在图像中生成文字，后期添加
    },

    "poster": {
        "zh": "海报设计，{subject}，大胆配色，留白设计",
        "en": "Poster design featuring {subject}, bold color scheme, minimalist with negative space",
        "text": None
    },

    "character": {
        "zh": "可爱的{character}角色，Q版风格",
        "en": "Cute chibi character of {character}, kawaii style, big expressive eyes, soft colors",
        "text": None
    },
}


def convert_prompt(chinese_prompt: str) -> str:
    """
    将中文 prompt 转换为英文
    """
    english_parts = []

    for cn, en in TRANSLATIONS.items():
        if cn in chinese_prompt:
            english_parts.append(en)
            chinese_prompt = chinese_prompt.replace(cn, "")

    # 处理剩余的中文（如果有）
    if chinese_prompt.strip():
        english_parts.append(f"# TODO翻译: {chinese_prompt.strip()}")

    return ", ".join(english_parts) if english_parts else "Describe your image in English"


def build_prompt(template_name: str, **kwargs) -> dict:
    """
    构建 prompt
    返回: {"generate": 生成用的prompt, "text": 后期要添加的文字}
    """
    template = PROMPTS_TEMPLATES.get(template_name, PROMPTS_TEMPLATES["daily_card"])

    return {
        "generate": template["en"].format(**kwargs),
        "text": template["text"]
    }


# 示例使用
if __name__ == "__main__":
    print("=" * 50)
    print("Prompt 中英文转换示例")
    print("=" * 50)

    # 示例 1：直接转换
    print("\n示例 1: 直接转换")
    cn = "手绘风格，纸张质感，米黄色背景"
    en = convert_prompt(cn)
    print(f"中文: {cn}")
    print(f"英文: {en}")

    # 示例 2：使用模板
    print("\n示例 2: 使用模板")
    result = build_prompt("daily_card", theme="a cute banana cat")
    print(f"生成用: {result['generate']}")
    print(f"后期文字: {result['text'] or '(无文字，后期添加)'}")

    # 示例 3：完整的每日一签流程
    print("\n" + "=" * 50)
    print("完整流程建议:")
    print("=" * 50)
    print("""
步骤 1: 用英文 prompt 生成图像（不包含文字）
  python3 nanobanana_generator.py \\
    --prompt "A cute banana character, hand-drawn sketch style, paper texture, minimalist composition, cream background"

步骤 2: 给图像添加中文文字
  python3 add_text_to_image.py \\
    output/nanobanana_cute_1.png \\
    "每日一签：保持好奇，保持热爱"

这样生成的图像质量更好，文字也更清晰！
    """)
