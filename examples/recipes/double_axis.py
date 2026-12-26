"""双纵轴与独立单位。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf
import numpy as np

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

x = np.arange(1, 9)
# left、right 共享同一横坐标，不对比例作隐式换算。
fig = pf.plot(
    "dual_axis",
    x,
    [8, 13, 16, 20, 23, 24, 25, 29],
    [0.21, 0.35, 0.29, 0.35, 0.45, 0.67, 0.61, 0.79],
    left_label="Count",
    right_label="Fraction",
    right_limits=(0, 1),
    bar_width=0.55,
)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
