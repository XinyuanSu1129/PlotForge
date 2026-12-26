"""多组别火山图与共同阈值。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

from scipy.stats import norm

rng = np.random.default_rng(188)
result = pf.Figure(1, 3, sharey=True, size=(10.5, 4.3), style=journal("三种工艺的差异分析"))
for i, ax in enumerate(result.axes):
    effect = rng.normal(.18 * (i - 1), .75, 460)
    p = 2 * norm.sf(abs(effect) / rng.uniform(.48, 1.05, len(effect)))
    hit = (p <= .05) & (abs(effect) >= 1)
    colors = np.where(hit, np.where(effect < 0, "#267e89", "#c45630"), "#bfccd2")
    ax.scatter(effect, -np.log10(p), c=colors, s=11, alpha=.8, linewidths=0)
    for pos in [-1, 1]:
        ax.axvline(pos, ls="--", color="#789199", lw=.9)
    ax.axhline(-np.log10(.05), color="#789199", lw=.9, ls="--")
    ax.set(xlim=(-3.4, 3.4), title=f"工艺 {i+1}   /   达阈值 {hit.sum()}", xlabel="效应量")
result.ax().set_ylabel("−log₁₀(P)  ·  未校正")
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
print(pf.check_quality(result.figure)["issues"])
result.close()
