"""交互作用强度气泡图 · plot_interaction_matrix。模拟数据。"""

import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export
from regression_fit import experiment, names

_, _, interactions, *_ = experiment()
# 输入逐样本张量，单元格代表一侧的分摊值。完整二元项为对称两格之和。
result = pf.plot(
    "interaction_matrix", values=interactions, columns=names,
    max_point_area=1160, colormap="viridis_r", show_values=True, fmt="{:.3f}",
    colorbar_label="平均绝对交互值（ΔE）", figure_size=(7.4, 6.2),
    config=journal("颜料老化  ·  SHAP 交互强度"),
)
export(result, __file__)
