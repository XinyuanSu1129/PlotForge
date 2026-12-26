"""双列桑基图 · plot_sankey。模拟数据。"""

import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

result = pf.plot(
    "sankey",
    source=["红色", "红色", "黄色", "黄色", "绿色", "绿色", "蓝色", "蓝色"],
    target=["赤铁矿", "朱砂", "针铁矿", "赤铁矿", "孔雀石", "蓝铜矿", "蓝铜矿", "群青"],
    values=[38, 24, 35, 6, 31, 8, 27, 15],
    gap=.046, node_width=.025, alpha=.58, show_values=True, figure_size=(8, 5.3),
    config=pf.settings(preset=journal("色层与主要矿物  ·  样品数"),
                       canvas=dict(palette=("#bd5343", "#d69b32", "#268e79", "#376ea7"))),
)
export(result, __file__)
