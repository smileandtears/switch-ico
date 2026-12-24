#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
img2ico.py —— 将图片（JPG/PNG/WebP/BMP/GIF 等）转换为 Windows .ico 图标文件

依赖：Pillow  (pip install Pillow)

用法示例：
    python img2ico.py alice.jpg
        -> 生成同目录下的 alice.ico（默认 16/32/48/64/128/256 多尺寸）

    python img2ico.py alice.jpg -o avatar.ico
    python img2ico.py alice.jpg -s 16,32,48,256
    python img2ico.py alice.jpg --mode cover       # 居中裁剪成正方形（铺满）
    python img2ico.py alice.jpg --mode contain     # 默认：保持比例 + 透明留边
    python img2ico.py alice.jpg --mode stretch     # 拉伸铺满（会变形）
"""

import argparse
import os
import sys

from PIL import Image, ImageOps

DEFAULT_SIZES = [16, 32, 48, 64, 128, 256]
MAX_SIZE = 256


def parse_sizes(text: str):
    sizes = []
    for part in text.split(","):
        part = part.strip().lower().removesuffix("px")
        if not part:
            continue
        try:
            n = int(part)
        except ValueError:
            raise argparse.ArgumentTypeError(f"无效的尺寸: {part}")
        if not 1 <= n <= MAX_SIZE:
            raise argparse.ArgumentTypeError(f"尺寸必须在 1~{MAX_SIZE} 之间: {part}")
        sizes.append(n)
    if not sizes:
        raise argparse.ArgumentTypeError("至少需要一个尺寸")
    # 去重 + 从大到小排序（256 作主图）
    return sorted(set(sizes), reverse=True)


def make_square(img: Image.Image, mode: str) -> Image.Image:
    """把任意比例的图像处理成正方形 RGBA 画布。"""
    img = img.convert("RGBA")
    w, h = img.size
    if w == h:
        return img

    if mode == "stretch":
        side = max(w, h)
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        canvas.paste(img.resize((side, side), Image.LANCZOS), (0, 0))
        return canvas

    if mode == "cover":
        # 居中裁剪成正方形
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        return img.crop((left, top, left + side, top + side))

    # contain：保持宽高比，居中，透明留边（默认）
    side = max(w, h)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(img, ((side - w) // 2, (side - h) // 2))
    return canvas


def convert(input_path: str, output_path: str, sizes, mode: str = "contain") -> None:
    with Image.open(input_path) as src:
        src = ImageOps.exif_transpose(src)  # 按 EXIF 方向自动旋转（手机照片）
        square = make_square(src, mode)

    # 主图用最大尺寸，Pillow 会按 sizes 自动生成各尺寸帧
    square = square.resize((max(sizes), max(sizes)), Image.LANCZOS)

    # ICO 中 ≤256 的帧用 PNG 压缩存储，兼容性最好
    square.save(
        output_path,
        format="ICO",
        sizes=[(s, s) for s in sizes],
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="将图片转换为 .ico 图标文件（支持多尺寸）"
    )
    parser.add_argument("input", help="输入图片路径（jpg/png/webp/bmp/gif 等）")
    parser.add_argument(
        "-o", "--output", dest="output", default=None,
        help="输出 .ico 路径；默认与输入同名、同目录，扩展名为 .ico",
    )
    parser.add_argument(
        "-s", "--sizes", type=parse_sizes, default=DEFAULT_SIZES,
        help="图标尺寸列表，逗号分隔，例如 16,32,48,256（默认 16,32,48,64,128,256）",
    )
    parser.add_argument(
        "--mode", choices=["contain", "cover", "stretch"], default="contain",
        help="非正方形图片的处理方式: contain=保持比例透明留边(默认) / cover=居中裁剪 / stretch=拉伸",
    )
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"错误：找不到输入文件: {args.input}", file=sys.stderr)
        return 1

    output = args.output or os.path.splitext(args.input)[0] + ".ico"
    if os.path.abspath(output) == os.path.abspath(args.input):
        print("错误：输出文件不能与输入文件相同", file=sys.stderr)
        return 1

    try:
        convert(args.input, output, args.sizes, args.mode)
    except Exception as exc:  # noqa: BLE001
        print(f"转换失败: {exc}", file=sys.stderr)
        return 1

    size_kb = os.path.getsize(output) / 1024
    print(f"已生成: {output}")
    print(f"  尺寸: {', '.join(str(s) for s in sorted(args.sizes))}")
    print(f"  大小: {size_kb:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
