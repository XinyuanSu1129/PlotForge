"""断轴与误差棒。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing, Figure, theme
from plotforge.annotations import *
from plotforge.drawing import *


from plotforge import BarStyle, ErrorbarStyle

f = Figure(rows=2, sharex=True, heights=[1, 1.3], size=(6, 5))
for panel in [0, 1]:
    f.add_bar([1, 2, 3], [3, 6, 94], panel=panel, style=BarStyle(width=0.54))
    f.add_errorbar([1, 2, 3], [3, 6, 94], yerr=[0.5, 0.6, 2], panel=panel, style=ErrorbarStyle(fmt="none"))
f.break_y((0, 8), (88, 98))  # 下段、上段范围，斜线提示不连续

# 导出后关闭窗口。重复运行会保留已有文件。
f.save(here.parent / "images" / (Path(__file__).stem + ".png"), dpi=170)
f.close()
