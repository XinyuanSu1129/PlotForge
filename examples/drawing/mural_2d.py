"""壁画二维投影与局部放大。输入照片后同时导出纯样块和标注版，省略照片使用合成纹理。"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.examples.drawing.surface_image import draw, sample

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", nargs="?", type=Path, help="本地照片路径")
    parser.add_argument("--out", type=Path, default=here.parent / "images", help="保存目录")
    args = parser.parse_args()
    if args.photo:
        with Image.open(args.photo) as src:
            photo = ImageOps.exif_transpose(src).convert("RGBA")
    else:
        photo = sample()
    # 同目录 surface_image.py 定义裁剪范围、样块投影、放大像素和标注位置。
    for labels in (False, True):
        drawing = draw(photo, labels=labels)
        stem = "mural_2d" if labels else "mural_2d_clean"
        for fmt in ("png", "svg", "pdf"):
            print(drawing.save(args.out / f"{stem}.{fmt}", dpi=300, transparent=True))
