"""主色提取 · find_most_color_pixel。直接运行即可在 images 目录得到同名 PNG。"""

import sys
from pathlib import Path

# 从源码运行时优先导入相邻的包。No installation needed in a source checkout.
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
import numpy as np
from plotforge import Plotter

# 1. 生成可复现的演示数据，实际使用时替换这一段即可。
from io import BytesIO
from PIL import Image, ImageDraw
from plotforge import Drawing

# 模拟釉面碎片。统计对象是未压缩 RGB 像素，避免 JPEG 改变颜色。
im = Image.new("RGB", (720, 480), "#216674")
brush = ImageDraw.Draw(im)
rng = np.random.default_rng(26)
for _ in range(750):
    x, y = rng.uniform((0, 0), im.size)
    r = rng.uniform(2, 18)
    brush.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice(["#e6be78", "#afd4c6", "#103e51"]))
source = BytesIO()
im.save(source, format="PNG")
source.seek(0)
p = Plotter(show=False)
rgb, color = p.find_most_color_pixel(image_path=source, print_details=True, show_image=False)
fraction = sum(count for count, value in im.getcolors() if value == rgb) / (im.width * im.height)

# 原图与提取结果共用同一版面。
d = Drawing(780, 340)
d.image(im, 24, 58, 384, 256, resolution=2)
d.text(216, 28, "合成釉面纹理", 14)
d.rect(448, 128, 305, 186, color, corner_radius=8)
d.text(600, 90, f"{color.upper()}   /   {fraction:.1%}", 19, fontweight="bold")
d.text(600, 44, f"主色   RGB {rgb}", 14)
print(d.save(here / "images" / (Path(__file__).stem + ".png"), dpi=240))
