"""节点链接网络图 · plot_network。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

# 无向边，每对节点只提供一次。横向层次仅表示样品、检测与档案三个类别。
edges = [(0, 3, 4), (0, 4, 2), (1, 3, 1), (1, 4, 5), (1, 5, 2), (2, 4, 2),
         (2, 6, 3), (3, 7, 3), (4, 7, 4), (4, 8, 2), (5, 8, 3), (6, 8, 5)]
weights = np.zeros((9, 9))
for i, j, w in edges:
    weights[i, j] = weights[j, i] = w
result = pf.plot("network", values=weights, labels="S1 S2 S3 M1 M2 M3 M4 D1 D2".split(),
                 groups=[0, 0, 0, 1, 1, 1, 1, 2, 2], point_area=980, line_color="#6c91a8",
                 positions=[(0, 1), (0, 0), (0, -1), (2, 1.5), (2, .5), (2, -.5), (2, -1.5), (4, .8), (4, -.8)],
                 line_width=6, alpha=.72, figure_size=(7.6, 5.6),
                 config=journal("样品 S  ·  检测 M  ·  档案 D    /    线宽表示关联次数"))
export(result, __file__)
