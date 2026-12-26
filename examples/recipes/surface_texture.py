"""透视贴图、原图定位与表面坐标。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

from plotforge.drawing import block

fig = pf.Drawing(760, 415)
faces = block(
    fig,
    (265, 38),
    [pf.Layer("底层", 72, "#c3a883", "grain", density=0.2), pf.Layer("涂层", 17, "#a64935")],
    width=433,
    depth=185,
    slope=0.25,
    rise=0.8,
    top_texture=False,
)
# 顶面四点来自实际多边形，裁剪框为原图比例，避免手工估算斜率。
# 模拟二维元素强度场，颜色仅表示归一化强度。
import numpy as np
from PIL import Image

y, x = np.mgrid[-1:1:800j, -1.5:1.5:1200j]
field = np.exp(-5 * ((x + 0.1) ** 2 + (y + 0.3) ** 2)) + 0.78 * np.exp(-7 * ((x - 0.6) ** 2 + (y - 0.4) ** 2))
field += np.random.default_rng(29).normal(0, 0.065, x.shape)
im = Image.fromarray(matplotlib.colormaps["magma"](np.clip(field, 0, 1), bytes=True))

layer = fig.surface_image(im, faces[-1][2], crop=(0.1, 0.1, 0.9, 0.9), units="relative", resolution=1.7)
print(layer.pixel(*layer.uv(0.5, 0.5)))
fig.magnifier(im, layer, (581, 303), (115, 316), radius=72, span=180)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
