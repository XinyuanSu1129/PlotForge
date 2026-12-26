"""SHAP 特征重要性总览图 · plot_shap_summary。模拟数据。"""

import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export
from regression_fit import experiment, names

features, contributions, *_ = experiment()
result = pf.plot(
    "shap_summary", features=features, shap_values=contributions, columns=names,
    sort=True, point_area=14, alpha=.78, colormap="Spectral_r", line_width=1.2,
    colorbar_label="特征取值（各列独立归一化）", figure_size=(9, 5.4),
    config=journal("颜料老化  ·  特征重要性", "SHAP 贡献（ΔE）", "特征及平均绝对贡献"),
)
export(result, __file__)
