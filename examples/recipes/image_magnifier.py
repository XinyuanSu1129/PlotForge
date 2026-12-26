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

# 可把 sample() 换成本地文件路径。合成图 1200 × 800 像素，左上角为原点。
from plotforge.examples.drawing.surface_image import sample

source = sample()

fig = pf.Drawing(850, 390)
# 组变换后再放大，取样位置仍由原图像素确定。
with fig.group("photo", origin=(25, 25)):
    layer = fig.image(source, 0, 0, 510, 340, resolution=2)
fig.transform_group("photo", dx=8)
point = (815, 430)
print(layer.pixel(*layer.point(*point)))
fig.magnifier(source, layer, point, (692, 210), radius=122, span=225)
fig.text(692, 53, "局部细节", 15)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
