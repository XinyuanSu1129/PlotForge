"""极坐标热图 · plot_polar_heatmap。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

t = np.arange(12)
values = np.array([52 + 13 * np.cos((t - i * .48) * np.pi / 6) + 1.6 * i for i in range(6)])
result = pf.plot("polar_heatmap", values=values, rows=[f"P{i}" for i in range(1, 7)],
                 columns=[f"{i}月" for i in range(1, 13)], gap=42, line_width=1.2,
                 colormap="BrBG", colorbar_min=35, colorbar_max=75, colorbar_label="相对湿度（%）",
                 config=journal("六个监测点  ·  月均湿度"))
export(result, __file__)
