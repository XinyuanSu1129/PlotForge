"""正负偏差面积 · plot_area"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
from plotforge import Plotter, Style, Export, Axis

p = Plotter(
    show=False,
    save_path=here / "images",
    style=Style(x=Axis(label="时间（h）"), y=Axis(label="相对偏差"), export=Export(dpi=160)),
)
p.plot_area(
    range(10),
    [1, 4, 2, -3, -4, 1, 5, 3, -2, 1],
    baseline=0,  # 上下两色的分界
    positive="#206e7a",
    negative="#b64f39",  # 基线两侧的填充色
    alpha=0.42,
    linewidth=1.8,
)  # 填充不透明度和轮廓线宽
