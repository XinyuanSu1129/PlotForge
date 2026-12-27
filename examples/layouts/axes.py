"""散点图与连续色标。用同一坐标轴上的点表示三个测量变量。"""

import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge import ColorbarStyle, Figure, theme

# 模拟样品。横纵坐标表示两种测量值，第三个变量通过色标读取。
rng = np.random.default_rng(26)
moisture = rng.uniform(4, 18, 90)
porosity = 8 + .64 * moisture + rng.normal(0, 1.6, len(moisture))
strength = 42 - 1.3 * porosity + rng.normal(0, 2.2, len(moisture))

fig = Figure(size=(7, 4.5), style=theme("journal"))
points = fig.add_scatter(moisture, porosity, c=strength, point_area=54, colormap="viridis",
                         edge_color="white", line_width=.5)
fig.set_axes(xlabel="含水率（%）", ylabel="孔隙率（%）")
bar = fig.add_colorbar(points, style=ColorbarStyle(label="抗压强度（MPa）"))
bar.ax.yaxis.label.set_fontfamily(fig.family)
print(fig.save(here.parent / "images" / f"{Path(__file__).stem}.png", dpi=230))
fig.close()
