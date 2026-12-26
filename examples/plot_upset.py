"""UpSet 集合交集图 · plot_upset。模拟数据。"""

import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

# 每一行代表一件模拟样品，1 表示该方法检出目标矿物。
patterns = ["1111", "1100", "1010", "1000", "0100", "1110", "0011", "0001", "0111", "0010"]
values = np.repeat([[int(c) for c in row] for row in patterns],
                   [49, 25, 18, 16, 13, 11, 9, 7, 5, 3], axis=0)
result = pf.plot(
    "upset", values=values, columns=["拉曼", "红外", "XRD", "偏光显微"],
    sort=True, show_values=True, point_area=106, line_width=2.4, bar_width=.63,
    neutral_color="#d5e2e7", figure_size=(8.5, 5.3),
    config=journal("矿物检出  ·  四种方法的交集", "检出组合（行名旁为检出总数）", "独占组合样品数"),
)
export(result, __file__)
