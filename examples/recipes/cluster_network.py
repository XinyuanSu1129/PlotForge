"""层次聚类网络与模块互作。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

from scipy.cluster.hierarchy import linkage, cut_tree
from scipy.spatial.distance import pdist, squareform

rng = np.random.default_rng(71)
x = np.repeat(rng.normal(size=(3, 8)) * 1.35, 6, axis=0) + rng.normal(0, .43, (18, 8))
distance = pdist(x)
clusters = cut_tree(linkage(distance, method="ward"), n_clusters=3).ravel()
weights = np.exp(-squareform(distance) / 3)
# 以组间相似度的第 95 百分位作筛选阈值，保留少量跨组连接。
cutoff = np.quantile(weights[clusters[:, None] != clusters], .95)
positions = np.empty((len(x), 2))
for i, center in enumerate([(0, .97), (-1.1, -.68), (1.1, -.68)]):
    idx = np.flatnonzero(clusters == i)
    angles = np.arange(len(idx)) * 2 * np.pi / len(idx)
    positions[idx] = center + .51 * np.column_stack([np.cos(angles), np.sin(angles)])
result = pf.plot("network", values=weights, groups=clusters, positions=positions,
                 threshold=cutoff, labels=np.arange(1, len(x) + 1), line_color="#597f90",
                 point_area=475, line_width=3.5, alpha=.56, figure_size=(8, 6),
                 config=journal("样品相似度  ·  Ward 聚类  /  三个模块"))
export(result, __file__)
