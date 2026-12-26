"""正负偏差面积 · plot_area"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
from plotforge import Plotter, Style, Export, Axis, Canvas, Frame

p = Plotter(
    show=False,
    save_path=here / "images",
    style=Style(
        canvas=Canvas(size=(8, 4.6), gradient=None),
        x=Axis(label="时间（h）", step=2),
        y=Axis(label="相对偏差（%）", limits=(-5, 6)),
        frame=Frame(grid_axis="y", top=False, right=False),
        export=Export(dpi=240),
    ),
)
p.plot_area(
    range(21),
    [1, 3, 4, 2, 1, -3, -4, -2, 1, 3, 5, 4, 3, 1, -2, -3, -1, 1, 3, 2, 1],
    baseline=0,  # 上下两色的分界
    positive="#206e7a",
    negative="#b64f39",  # 基线两侧的填充色
    alpha=0.42,
    linewidth=1.8,
)  # 填充不透明度和轮廓线宽
