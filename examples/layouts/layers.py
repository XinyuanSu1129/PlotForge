"""拟合与区间叠加。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing, Figure, theme
from plotforge.annotations import *
from plotforge.drawing import *


import numpy as np
from plotforge import FillStyle, ScatterStyle, FitStyle, Axis

x = np.arange(1.0, 9.0)
y = 1.4 * x + np.array([0.3, -0.8, 0.6, 0.5, -0.1, 0.6, -0.7, 0.4])
f = Figure(style=theme("thesis", x=Axis(label="时间（h）"), y=Axis(label="响应值")))
# 基准范围为固定容差，不表示统计置信区间。
f.add_band(x, 1.4 * x - 1, 1.4 * x + 1, style=FillStyle(), label="容差带")
f.add_scatter(x, y, style=ScatterStyle(s=48), label="实测")
line, coef = f.add_fit(x, y, degree=1, style=FitStyle(), label="线性拟合")
f.add_hline(0, color="#65757b", linewidth=0.8)
f.add_circle((6, y[5]), 10, mode="points", color="#b94f35")
f.add_text((0.95, 0.13), f"斜率 = {coef[0]:.2f}", coordinates="axes", ha="right")
f.ax().legend()

# 导出后关闭窗口。重复运行会保留已有文件。
f.save(here.parent / "images" / (Path(__file__).stem + ".png"), dpi=170)
f.close()
