"""单特征依赖图 · plot_dependence。模拟数据。"""

import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export
from regression_fit import experiment, names

features, contributions, *_ = experiment()
result = pf.plot(
    "dependence", x=features[:, 0], y=contributions[:, 0],
    color_values=features[:, 1], colorbar_label="照度（lx）", colormap="viridis",
    point_area=34, alpha=.84, bins=14, line_color="#b94b38", line_width=2.1,
    config=journal("相对湿度  ·  单特征依赖", "相对湿度（%）", "湿度的 SHAP 贡献（ΔE）"),
)
export(result, __file__)
