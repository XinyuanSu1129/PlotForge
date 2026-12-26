"""矿物制样流程。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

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
d = Drawing(1390, 361, seed=26)

# 组件与说明文字分层，可单独替换某一步的绘图函数或标题。
stages = [
    (specimen, "原矿截面", "观察矿物共生与包裹关系"),
    (milling, "研磨分级", "统一研磨与筛分条件"),
    (separation, "富集蓝粉", "保持相同粒级进行富集"),
    (coating, "调胶模拟", "统一胶结介质与膜厚"),
]
for i, (paint, title, note) in enumerate(stages):
    x = 32 + 340 * i  # 每个面板间距
    with d.group(title, origin=(x, 0)):
        d.line((0, 338), (315, 338), "#a3bfbc", 0.8)
        d.line((0, 338), (53, 338), "#16767b", 3)
        d.text(0, 310, "0" + str(i + 1), 17, "#187277", ha="left", fontweight="bold")
        d.text(47, 310, title, 17, ha="left", fontweight="bold")
        with d.group("图形", origin=(0, 74)):
            paint(d)
        d.text(158, 39, note, 13, "#395666")
    if i < 3:
        d.arrow((x + 310, 184), (x + 342, 184), size=12)

# SVG 保留矢量路径适合 PPT，PDF 用于印刷，PNG 用于快速预览。
for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / (Path(__file__).stem + "." + fmt), dpi=280, transparent=True)
