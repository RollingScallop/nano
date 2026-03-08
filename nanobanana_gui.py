#!/usr/bin/env python3
"""
NanoBanana 图像生成器 - 图形界面版本
使用 Google Vertex AI Imagen 模型生成图像
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import os
from datetime import datetime
import vertexai
from vertexai.preview.vision_models import ImageGenerationModel
from PIL import Image, ImageTk
import io


class NanoBananaGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("🍌 NanoBanana 图像生成器")
        self.root.geometry("800x700")
        self.root.resizable(True, True)

        # 配置
        self.project_id = "gen-lang-client-0206771162"
        self.location = "us-central1"
        self.output_dir = "./output"
        self.current_images = []

        # 初始化 Vertex AI
        try:
            vertexai.init(project=self.project_id, location=self.location)
            self.model = ImageGenerationModel.from_pretrained("imagen-4.0-generate-001")
            self.model_loaded = True
        except Exception as e:
            self.model_loaded = False
            messagebox.showerror("初始化错误", f"模型加载失败: {e}")

        self.setup_ui()

    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)

        # 标题
        title_label = ttk.Label(
            main_frame,
            text="🍌 NanoBanana 图像生成器",
            font=("SF Pro Display", 20, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 15))

        # 提示词输入区域
        prompt_frame = ttk.LabelFrame(main_frame, text="提示词 (Prompt)", padding="10")
        prompt_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        prompt_frame.columnconfigure(0, weight=1)

        self.prompt_text = scrolledtext.ScrolledText(
            prompt_frame,
            height=6,
            font=("SF Mono", 12),
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        self.prompt_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        prompt_frame.columnconfigure(0, weight=1)

        # 预设提示词
        preset_frame = ttk.Frame(main_frame)
        preset_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(preset_frame, text="快速预设:").grid(row=0, column=0, padx=(0, 10))

        presets = [
            "可爱风格",
            "写实风格",
            "卡通风格",
            "手绘风格"
        ]

        preset_prompts = {
            "可爱风格": "A super cute tiny nanobanana character, kawaii style, chibi, big expressive eyes, soft rounded shapes, pastel yellow and green colors, white background, high quality, adorable, 3D render, Pixar style",
            "写实风格": "Photorealistic nanobanana, macro photography, tiny banana, natural lighting, detailed texture, fresh and ripe, blurred natural background, high resolution, professional product photography",
            "卡通风格": "A fun cartoon nanobanana character, bold lines, vibrant colors, comic book style, playful expression, dynamic pose, flat design, simple background, colorful, fun and energetic",
            "手绘风格": "一只可爱的 nanobanana，拟物化手绘风格，模拟纸张质感，拒绝工业风的直线和直角，手画的歪歪扭扭感，配色方案背景米黄色 (#f9f7f1)，文字墨水蓝 (#2c3e50)，强调色荧光笔黄 (#f1c40f)，手写体，极简留白"
        }

        for i, preset in enumerate(presets):
            btn = ttk.Button(
                preset_frame,
                text=preset,
                command=lambda p=preset_prompts[preset]: self.set_prompt(p),
                width=10
            )
            btn.grid(row=0, column=i+1, padx=3)

        # 参数设置
        params_frame = ttk.Frame(main_frame)
        params_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 数量
        ttk.Label(params_frame, text="数量:").grid(row=0, column=0, padx=(0, 5))
        self.num_var = tk.StringVar(value="2")
        num_spinbox = ttk.Spinbox(
            params_frame,
            from_=1,
            to=4,
            textvariable=self.num_var,
            width=5
        )
        num_spinbox.grid(row=0, column=1, padx=(0, 20))

        # 比例
        ttk.Label(params_frame, text="比例:").grid(row=0, column=2, padx=(0, 5))
        self.ratio_var = tk.StringVar(value="1:1")
        ratio_combo = ttk.Combobox(
            params_frame,
            textvariable=self.ratio_var,
            values=["1:1", "3:4", "4:3", "16:9", "9:16"],
            width=8,
            state="readonly"
        )
        ratio_combo.grid(row=0, column=3, padx=(0, 20))

        # 生成按钮
        self.generate_btn = ttk.Button(
            params_frame,
            text="🎨 生成图像",
            command=self.generate_images,
            width=15
        )
        self.generate_btn.grid(row=0, column=4)

        # 保存按钮
        self.save_btn = ttk.Button(
            params_frame,
            text="💾 保存全部",
            command=self.save_all_images,
            width=12,
            state="disabled"
        )
        self.save_btn.grid(row=0, column=5, padx=(10, 0))

        # 结果显示区域
        result_frame = ttk.LabelFrame(main_frame, text="生成结果", padding="10")
        result_frame.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)

        # 图像显示画布
        self.canvas_frame = ttk.Frame(result_frame)
        self.canvas_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(5, 3)
        )
        status_bar.grid(row=5, column=0, sticky=(tk.W, tk.E))

    def set_prompt(self, prompt):
        """设置提示词"""
        self.prompt_text.delete(1.0, tk.END)
        self.prompt_text.insert(1.0, prompt)

    def generate_images(self):
        """生成图像"""
        if not self.model_loaded:
            messagebox.showerror("错误", "模型未加载，请检查 Google Cloud 认证")
            return

        prompt = self.prompt_text.get(1.0, tk.END).strip()
        if not prompt:
            messagebox.showwarning("警告", "请输入提示词")
            return

        # 禁用按钮
        self.generate_btn.config(state="disabled")
        self.status_var.set("正在生成图像，请稍候...")

        # 在后台线程中生成
        thread = threading.Thread(target=self._generate_thread, args=(prompt,))
        thread.daemon = True
        thread.start()

    def _generate_thread(self, prompt):
        """后台生成线程"""
        try:
            num_images = int(self.num_var.get())
            aspect_ratio = self.ratio_var.get()

            # 生成图像
            response = self.model.generate_images(
                prompt=prompt,
                number_of_images=num_images,
                aspect_ratio=aspect_ratio,
                negative_prompt="blurry, low quality, distorted, ugly",
                person_generation="allow_all",
                safety_filter_level="block_some",
                add_watermark=False,
            )

            self.current_images = []
            for img in response.images:
                pil_img = img._pil_image
                if pil_img.mode != "RGB":
                    pil_img = pil_img.convert("RGB")
                self.current_images.append(pil_img)

            # 在主线程中显示结果
            self.root.after(0, self._show_results)

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("生成失败", str(e)))
            self.root.after(0, lambda: self.generate_btn.config(state="normal"))
            self.root.after(0, lambda: self.status_var.set("生成失败"))

    def _show_results(self):
        """显示生成结果"""
        # 清空之前的显示
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()

        # 显示新图像
        for i, img in enumerate(self.current_images):
            frame = ttk.Frame(self.canvas_frame, padding=5)
            frame.grid(row=i//2, column=i%2, padx=5, pady=5)

            # 缩放图像以适应显示
            display_img = img.copy()
            display_img.thumbnail((350, 350), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(display_img)

            # 图像标签
            img_label = ttk.Label(frame, image=photo)
            img_label.image = photo  # 保持引用
            img_label.grid(row=0, column=0)

            # 图像编号
            num_label = ttk.Label(frame, text=f"图像 {i+1}")
            num_label.grid(row=1, column=0, pady=(5, 0))

        # 更新状态
        self.generate_btn.config(state="normal")
        self.save_btn.config(state="normal")
        self.status_var.set(f"✓ 成功生成 {len(self.current_images)} 张图像")

    def save_all_images(self):
        """保存所有图像"""
        if not self.current_images:
            return

        # 选择保存目录
        save_dir = filedialog.askdirectory(
            title="选择保存目录",
            initialdir=os.path.abspath(self.output_dir)
        )

        if save_dir:
            try:
                os.makedirs(save_dir, exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

                for i, img in enumerate(self.current_images, 1):
                    filename = os.path.join(save_dir, f"nanobanana_{timestamp}_{i}.png")
                    img.save(filename)

                self.status_var.set(f"✓ 已保存 {len(self.current_images)} 张图像到: {save_dir}")
                messagebox.showinfo("保存成功", f"已保存 {len(self.current_images)} 张图像")

            except Exception as e:
                messagebox.showerror("保存失败", str(e))


def main():
    root = tk.Tk()
    app = NanoBananaGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
