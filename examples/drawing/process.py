"""矿物制样流程。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing
from plotforge.drawing import coating, milling, separation, specimen

# 画布用逻辑单位定位，100 单位对应 1 英寸。固定随机种子使颗粒可复现。
stages = [
    (specimen, "原矿截面"),
    (milling, "研磨分级"),
    (separation, "富集蓝粉"),
    (coating, "调胶模拟"),
]
step = 340
d = Drawing(step * len(stages) + 30, 310, seed=26)
for i, (paint, title) in enumerate(stages):
    x = 32 + step * i
    with d.group(title, origin=(x, 0)):
        d.line((0, 287), (315, 287), "#a3bfbc", 0.8)
        d.line((0, 287), (53, 287), "#16767b", 3)
        d.text(0, 259, f"{i + 1:02}", 17, "#187277", ha="left", fontweight="bold")
        d.text(47, 259, title, 17, ha="left", fontweight="bold")
        with d.group("图形", origin=(0, 23)):
            paint(d)
    if i + 1 < len(stages):
        d.arrow((x + 310, 133), (x + step + 2, 133), size=12)

# SVG 保留矢量路径适合 PPT，PDF 用于印刷，PNG 用于快速预览。
for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / (Path(__file__).stem + "." + fmt), dpi=280, transparent=True)
