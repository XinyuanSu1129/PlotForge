"""自由标注与显著性。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing, Figure, theme
from plotforge.annotations import *
from plotforge.drawing import *


from plotforge import Plotter, Style, Axis

# panel 从 0 开始，offset 为 pt。标注在自动导出前应用。
s = Style(
    y=Axis(limits=(0, 10)),
    annotations=(
        Text((0.035, 0.94), "(a)", coordinates="axes", fontsize=15, fontweight="bold"),
        Bracket((1, 8), (3, 8), "p < 0.05", height=0.38, offset=(0, 9)),
        Circle((3, 7), 10, mode="points", color="#bd5538"),
        Arrow((3.55, 5.4), (3.09, 6.75), curvature=0.18),
        Text((3.58, 5.1), "最大值", bbox=dict(facecolor="white", edgecolor="none")),
        Rectangle((0.7, 0.5), 0.6, 4.5, facecolor="#428897", alpha=0.15),
        Ellipse((2, 4), 0.55, 1.3, linestyle="--"),
        Line((0.1, 0.8), (0.5, 0.8), coordinates="mixed", linestyle=":"),
    ),
)
p = Plotter(style=s, show=False, result="unified")
r = p.plot_errorbar([0, 1, 2, 3, 4], [2, 4, 4, 7, 3], yerr=0.25)
r.save(here.parent / "images" / "marks.png", dpi=160)
