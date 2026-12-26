"""显著性括号和区间说明。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

from plotforge.annotations import Bracket
import numpy as np
from scipy.stats import ttest_ind

# 模拟独立样本，误差线为均值的标准误，括号展示双侧 Welch 检验。
rng = np.random.default_rng(18)
groups = [rng.normal(mu, sd, 16) for mu, sd in [(4, 1.1), (5.6, 1.4)]]
means = [g.mean() for g in groups]
errors = [g.std(ddof=1) / np.sqrt(len(g)) for g in groups]
p = ttest_ind(*groups, equal_var=False).pvalue

fig = pf.Figure(size=(5, 4), style=pf.settings(y=dict(label="Response", limits=(0, 9.8))))
fig.add_bar([1, 2], means, yerr=errors, capsize=4, color=["#357b82", "#c37a54"], width=0.55)
fig.ax().set_xticks([1, 2], ["Control", "Test"])
for i, group in enumerate(groups, 1):
    fig.ax().scatter(
        i + rng.uniform(-0.18, 0.18, len(group)),
        group,
        s=28,
        zorder=4,
        facecolor="white",
        edgecolor="#163b4d",
        linewidth=0.85,
    )
fig.mark(Bracket((1, 8), (2, 8), f"p = {p:.3g}", height=0.35, offset=(0, 10)))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
