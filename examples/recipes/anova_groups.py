"""多组别方差分析图。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

from scipy.stats import f_oneway

rng = np.random.default_rng(25)
groups = [rng.normal(m, 2.1, 22) for m in (13, 14, 16, 17.5)]
f, p = f_oneway(*groups)
result = pf.Figure(style=journal("四种配方  ·  单因素方差分析", "配方", "强度（MPa）"), size=(7, 4.6))
ax = result.ax()
for i, values in enumerate(groups):
    color = result.style.canvas.palette[i]
    ax.scatter(i + rng.uniform(-.21, .21, len(values)), values, s=30, color=color, alpha=.48)
    ax.errorbar(i, values.mean(), yerr=values.std(ddof=1), fmt="o", color="#162f41", capsize=6, lw=2)
ax.set_xticks(range(4), list("ABCD"))
ax.set_ylim(7, 26)
ax.text(.5, .91, f"F(3, 84) = {f:.2f}     p = {p:.2g}     ·     均值 ± SD", ha="center", transform=ax.transAxes)
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
print(pf.check_quality(result.figure)["issues"])
result.close()
