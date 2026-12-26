"""图像放大镜与像素反查。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

# 合成裂隙网络。像素坐标从原图左上角开始。
from PIL import Image, ImageDraw
import numpy as np

rng = np.random.default_rng(71)
source = Image.new("RGB", (1200, 800), "#ecd3ad")
brush = ImageDraw.Draw(source)
for _ in range(25000):
    brush.point(tuple(rng.uniform((0, 0), source.size)), fill="#ad7452")
for angle in np.linspace(0, 2 * np.pi, 7, endpoint=False):
    point = np.array([815, 430])
    for i in range(74):
        end = point + 15 * np.array([np.cos(angle), np.sin(angle)]) + rng.normal(0, 5, 2)
        brush.line([tuple(point), tuple(end)], fill="#603829", width=max(1, 7 - i // 4))
        if i % 5 == 2:
            brush.line([tuple(end), tuple(end + rng.normal(0, 33, 2))], fill="#95664c", width=2)
        point = end


fig = pf.Drawing(850, 390)
# 组变换后再放大，取样位置仍由原图像素确定。
with fig.group("photo", origin=(25, 25)):
    layer = fig.image(source, 0, 0, 510, 340, resolution=2)
fig.transform_group("photo", dx=8)
point = (815, 430)
print(layer.pixel(*layer.point(*point)))
fig.magnifier(source, layer, point, (692, 210), radius=122, span=225)
fig.text(692, 53, "模拟裂隙", 15)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
