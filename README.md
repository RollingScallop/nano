# 🍌 NanoBanana 图像生成器

基于 Google Vertex AI Imagen 模型的图像生成工具，支持生成后添加中文文字。

## 项目结构

```
nano/
├── nanobanana_web.py           # Web 服务器主程序
├── nanobanana_generator.py     # 命令行生成工具
├── nanobanana_generator_notebook.py  # Jupyter Notebook 版本
├── nanobanana_gui.py           # 桌面 GUI 版本
├── nanobanana_simple.ipynb     # Jupyter Notebook 文件
├── add_text_to_image.py        # 图像中文文字添加工具
├── prompts_cn_to_en.py         # Prompt 中英文转换参考
├── generate.sh                 # 快速生成脚本
├── templates/
│   └── index.html              # Web 界面
├── output/                     # 生成的图像输出目录
└── README.md                   # 本文件
```

## 使用方法

### Web 界面（推荐）

```bash
cd ~/nano
python3 nanobanana_web.py
```

然后在浏览器打开 http://127.0.0.1:5001

### 命令行

```bash
cd ~/nano
python3 nanobanana_generator.py \
  --project-id gen-lang-client-0206771162 \
  --prompt "A cute banana character" \
  --num-images 2
```

### 快速脚本

```bash
cd ~/nano
bash generate.sh
```

## 功能特性

- ✅ 使用英文提示词生成高质量图像
- ✅ 生成后添加中文文字（避免乱码）
- ✅ 多种预设风格（可爱、写实、卡通、手绘）
- ✅ 自定义提示词支持
- ✅ Web 界面操作简单

## 推荐工作流程

1. 使用英文提示词生成图像（图像质量更好）
2. 在图片下方输入框输入要添加的中文文字
3. 点击「顶部」或「底部」按钮添加文字
4. 下载带中文文字的最终图像

## 配置

- **Google Cloud 项目**: gen-lang-client-0206771162
- **模型**: imagen-4.0-generate-001
- **区域**: us-central1
- **端口**: 5001

## 依赖

- Flask
- Pillow
- google-cloud-aiplatform
- vertexai

## 作者

Created with Claude Code
