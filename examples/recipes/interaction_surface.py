"""双特征交互效应图。仅绘制拟合模型中的湿度与照度乘积项，排除两个主效应。"""

from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regression_fit import pf, experiment, journal, limits, names, export

model = experiment()[-1]
x, y = [np.linspace(lo, hi, 121) for lo, hi in limits[:2]]
# 第一项交叉系数对应 (0, 1)，还原完整乘积项。
u, v = [(a - a.mean()) * 2 / np.ptp(a) for a in (x, y)]
z = model.coef_[len(names)] * np.outer(v, u)
result = pf.plot(
    "contour", x=x, y=y, z=z, levels=np.linspace(-4, 4, 17),
    filled=True, labels=False, colormap="RdBu_r", colorbar_label="交互项贡献（ΔE）",
    alpha=.94, figure_size=(8, 5.3),
    config=journal("湿度 × 光照  ·  双特征交互效应", "相对湿度（%）", "照度（lx）"),
)
ax = result.axes[0]
lines = ax.contour(x, y, z, levels=[-3, -2, -1, 0, 1, 2, 3], colors="#344658", linewidths=.65)
ax.clabel(lines, fmt="%g", fontsize=9)
export(result, __file__)
