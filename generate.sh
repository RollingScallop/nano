#!/bin/bash
# NanoBanana 快速生成脚本

# 修改这里的 PROMPT 来改变生成内容
PROMPT="一只可爱的香蕉猫，拟物化手绘：模拟纸张质感，拒绝工业风的直线和直角。所有边框必须使用 CSS border-radius 的不规则参数来模拟手画的歪歪扭扭感。配色方案：背景米黄色 (#f9f7f1)，模拟草稿纸。文字墨水蓝 (#2c3e50)，强调色荧光笔黄 (#f1c40f)。字体使用手写体，极简留白风格。"

# 运行生成
python3 nanobanana_generator.py \
  --project-id gen-lang-client-0206771162 \
  --prompt "$PROMPT" \
  --num-images 2 \
  --aspect-ratio 1:1
