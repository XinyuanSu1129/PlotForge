"""图像比例尺与圆形裁剪。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

# 可把 sample() 换成本地文件路径。合成图 1200 × 800 像素，左上角为原点。
from plotforge.examples.drawing.surface_image import sample

source = sample()

fig = pf.Drawing(810, 375)
layer = fig.image(source, 15, 25, 480, 320)
# 这里假设已标定每像素 0.01 mm，200 像素对应 2 mm。仅演示，不能用于未知尺度的图片。
fig.scale_bar(layer, (95, 720), 200, "2 mm", color="#14344a", lw=3, offset=11)
cut = pf.Photo(source).crop((0.28, 0.2, 0.68, 0.8), units="relative").mask()
fig.image(cut.image, 525, 65, 250, 250)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
