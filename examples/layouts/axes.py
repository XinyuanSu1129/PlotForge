"""双轴与色标。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing, Figure, theme
from plotforge.annotations import *
from plotforge.drawing import *


from plotforge import ColorbarStyle, LineStyle, MarkerStyle

f = Figure(cols=2, size=(10, 4))
x = [1, 2, 3, 4]
f.add_line(x, [1, 2, 3, 4], style=(LineStyle(), MarkerStyle()))
right = f.secondary(0, axis="y")  # 返回可独立设置范围的右轴
f.add_line(x, [23, 19, 24, 31], panel=right, color="#ac503c")
points = f.add_scatter(x, [1, 3, 2, 4], panel=1, c=[4, 6, 7, 8], s=96, cmap="viridis")
f.add_colorbar(points, panel=1, style=ColorbarStyle(label="强度"))

# 导出后关闭窗口。重复运行会保留已有文件。
f.save(here.parent / "images" / (Path(__file__).stem + ".png"), dpi=170)
f.close()
