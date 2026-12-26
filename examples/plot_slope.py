"""两期斜率图 · plot_slope"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
from plotforge import Plotter, Style, Export, Frame, Canvas

p = Plotter(
    show=False,
    save_path=here / "images",
    style=Style(
        canvas=Canvas(gradient=None, size=(8, 4.8)),
        title="处理前后的明度变化（L*）",
        frame=Frame(grid=False),
        export=Export(dpi=240),
    ),
)
p.plot_slope(
    ["样品 A", "样品 B", "样品 C", "样品 D"],
    [35, 28, 18, 12],
    [29, 42, 24, 10],  # 类别和两期同序观测
    stages=("初始", "处理后"),  # 左右阶段名称
    increase="#206e7a",
    decrease="#b64f39",  # 上升、下降颜色
    marker="o",
    linewidth=2,
    fmt="{:.1f}",
)  # 端点形状、线宽、标签精度
