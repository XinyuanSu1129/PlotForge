"""保存方式与层次对照。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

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
d = Drawing(970, 447, seed=26)

# label 为图例文字，thickness 为可视厚度，color 为基色，texture 为纹理，code 为层编号。
a = Layer("颜料层", 29, "#304351", "solid", "A")
b = Layer("白灰层", 45, "#faedcf", "fibers", "B")
c = Layer("地仗层", 74, "#d9bd98", "grain", "C")
e = Layer("过渡层", 66, "#92b6b0", "hatch", "E")
wall = Layer("支撑体", 113, "#c77b58", "brick", "D")
# 相同层保持相同厚度。原址与揭取剖面只改变过渡层。
for x, layers, title in [(34, [a, b, c, wall], "原址保存"), (364, [a, b, c, e, wall], "馆藏揭取")]:
    section(d, (x, 73), layers, length=322, spacing=31)  # 统一剖面高度及砖纹间距
    d.text(x + sum(i.thickness for i in layers) / 2, 32, title, 17, fontweight="bold")
for i, layer in enumerate([a, b, c, wall, e]):
    y = 345 - i * 55
    shape = d.rect(760, y - 13, 34, 26, layer.color, "#7c746a", 0.4)
    texture(d, shape, layer, spacing=9)
    d.text(817, y, layer.code, 14, fontweight="bold")
    d.text(845, y, layer.label, 14, ha="left")

# SVG 保留矢量路径适合 PPT，PDF 用于印刷，PNG 用于快速预览。
for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / (Path(__file__).stem + "." + fmt), dpi=280, transparent=True)
