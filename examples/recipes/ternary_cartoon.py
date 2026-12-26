"""卡通风格三元图与分组百分比刻度。模拟三种灰泥配方。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regression_fit import pf, journal, export
import numpy as np

rng = np.random.default_rng(450)
parts = np.vstack([rng.dirichlet(a, 16) for a in [(15, 4, 4), (5, 13, 5), (4, 5, 14)]])
cfg = pf.settings(
    preset=journal("灰泥配方  ·  三组分质量占比"),
    canvas=dict(palette=("#ff906c", "#65cfbd", "#ffce50"), face="#fffdf6"),
    font=dict(title=16, tick=11, label=13, note=9, weight="bold", color="#233953"),
)
result = pf.plot(
    "ternary", parts=parts, groups=np.repeat(["配方 A", "配方 B", "配方 C"], 16),
    labels=("细砂", "石灰", "黏土"), cartoon=True, show_ticks=True, divisions=5,
    point_area=118, marker="o", alpha=.95, line_width=2.4, grid_color="#a8a08d",
    figure_size=(7.6, 6.3), config=cfg,
)
export(result, __file__)
