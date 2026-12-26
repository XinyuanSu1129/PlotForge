"""两期斜率图 · plot_slope"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
from plotforge import Plotter, Style, Export, Frame

p = Plotter(show=False, save_path=here / "images", style=Style(frame=Frame(grid=False), export=Export(dpi=160)))
p.plot_slope(
    ["甲组", "乙组", "丙组"],
    [35, 28, 18],
    [26, 42, 22],  # 类别和两期同序观测
    stages=("初始", "处理后"),  # 左右阶段名称
    increase="#206e7a",
    decrease="#b64f39",  # 上升、下降颜色
    marker="o",
    linewidth=2,
    fmt="{:.1f}",
)  # 端点形状、线宽、标签精度
