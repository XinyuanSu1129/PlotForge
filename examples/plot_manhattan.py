"""曼哈顿图 · plot_manhattan。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

rng = np.random.default_rng(449)
groups = np.repeat(np.arange(1, 13), 250)
positions = np.tile(np.arange(250), 12)
p = rng.uniform(.0001, 1, len(groups))
labels = [""] * len(p)
# 构造三处局部信号，阈值按全部位置数进行 Bonferroni 校正。
for i, peak in enumerate([358, 1380, 2336]):
    d = np.arange(-20, 21)
    p[peak + d] *= 10 ** (-(6 + i) * np.exp(-abs(d) / 7))
    labels[peak] = f"S{i + 1}"
result = pf.plot("manhattan", groups=groups, positions=positions, p_values=p, labels=labels,
                 p_threshold=.05 / len(p), line_color="#d84932", line_width=1.15, line_style="--",
                 point_area=13, alpha=.8, config=pf.settings(
                     preset=journal("分区关联信号  ·  Bonferroni 阈值", "区段编号", "−log₁₀(P)"),
                     canvas=dict(palette=("#275882", "#2b9b93"))))
export(result, __file__)
