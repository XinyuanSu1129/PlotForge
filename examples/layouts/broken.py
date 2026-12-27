"""断轴柱状图与误差棒。两个纵轴区间共用横轴和同一组模拟数据。"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge import Figure, theme

labels = ["A", "B", "C", "D"]
means = [2, 3, 5, 35]
errors = [.3, .5, .6, 1.2]
fig = Figure(rows=2, sharex=True, heights=(1, 2), size=(6, 4.6), style=theme("journal"))
for panel in (0, 1):
    fig.add_bar(labels, means, panel=panel, bar_width=.56, color="#26777d")
    fig.add_errorbar(labels, means, yerr=errors, panel=panel, fmt="none", capsize=4, color="#18374b")
# 只隐藏两段之间的区间，保留所有误差棒端点。
fig.break_y((0, 7), (32, 38))
fig.set_axes(panel=1, xlabel="样品组", ylabel="浓度（mg/L）")
print(fig.save(here.parent / "images" / f"{Path(__file__).stem}.png", dpi=230))
fig.close()
