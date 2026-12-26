"""表层状态对照。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing, Figure, theme
from plotforge.annotations import *
from plotforge.drawing import *

# 画布用逻辑单位定位，100 单位对应 1 英寸。固定随机种子使颗粒可复现。
d = Drawing(1028, 291, seed=26)

# 层序从下到上，厚度使用相同逻辑单位。depth、slope、rise 控制投影方向。
for i, title in enumerate(["连续表层", "局部露底", "条带状露底"]):
    with d.group(title, origin=(107 + 341 * i, 68)):
        layers = [
            Layer("支撑层", 68, "#c9ac87", "grain"),
            Layer("底层", 17, "#f8e8c5"),
            Layer("表层", 11, "#bd5034", "crystal", density=0.65),
        ]
        faces = block(d, (0, 0), layers, width=209, depth=78, slope=0.24, rise=0.66)
        top = faces[-1][2]  # 最上层顶面，可作为裁剪边界
        if i == 1:
            for x, y in [(35, 134), (68, 143), (76, 161), (98, 152), (53, 162), (110, 174)]:
                d.poly(
                    [(x - 7, y), (x - 2, y + 5), (x + 7, y + 2), (x + 4, y - 4), (x - 3, y - 5)],
                    "#f9e5be",
                    "#9f482d",
                    0.65,
                )
        if i == 2:
            d.poly([(-9, 102), (200, 152), (189, 159), (-20, 109)], "#f9e5be", clip=True).set_clip_path(top)
        d.text(65, -39, title, 15, fontweight="bold")

# SVG 保留矢量路径适合 PPT，PDF 用于印刷，PNG 用于快速预览。
for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / (Path(__file__).stem + "." + fmt), dpi=280, transparent=True)
