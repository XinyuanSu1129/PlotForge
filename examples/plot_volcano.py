"""差异分析火山图 · plot_volcano。模拟数据。"""

import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

from scipy.stats import ttest_ind

# 900 个特征，各组 14 次独立模拟测量，先做 Welch 检验，再做 BH 校正。
rng = np.random.default_rng(122)
shift = np.r_[rng.normal(0, .25, 720), rng.normal(-1.3, .44, 90), rng.normal(1.4, .45, 90)]
before = rng.normal(0, .85, (14, len(shift)))
after = rng.normal(shift, .85, before.shape)
effect = after.mean(axis=0) - before.mean(axis=0)
p = ttest_ind(before, after, equal_var=False).pvalue
order = np.argsort(p)
adjusted = p[order] * len(p) / np.arange(1, len(p) + 1)
q = np.empty_like(p)
q[order] = np.minimum.accumulate(adjusted[::-1])[::-1].clip(max=1)
labels = [""] * len(q)
for sign in (-1, 1):
    i = np.argmin(np.where(sign * effect >= 1, q, np.inf))
    labels[i] = f"F{i + 1:03}"
result = pf.plot(
    "volcano", effect=effect, p_values=q, labels=labels,
    p_threshold=.05, effect_threshold=1, point_area=23, alpha=.75,
    neutral_color="#afbdc6", line_color="#698395", line_width=1.1, line_style="--",
    config=journal("光谱特征差异  ·  老化组与对照组", "平均 log₂ 强度差", "−log₁₀（BH 校正 P 值）"),
)
export(result, __file__)
