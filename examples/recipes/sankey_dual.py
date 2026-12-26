"""桑基图与双 Y 轴折线组图。左侧按区域汇总，右侧按月份汇总同一批模拟检测记录。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regression_fit import pf, journal, export
from plotforge.charts.composition.comparison import sankey_on
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

rng = np.random.default_rng(129)
month = np.repeat(np.arange(1, 13), [20, 28, 26, 35, 42, 50, 43, 53, 55, 67, 60, 58])
zone = rng.choice(["北壁", "东壁", "南壁", "西壁"], len(month))
scores = rng.normal(.69 + month * .016, .13)
status = np.select([scores >= .73, scores >= .6], ["确认", "待复核"], default="未识别")
flows = pd.crosstab(zone, status).loc[["北壁", "东壁", "南壁", "西壁"], ["确认", "待复核", "未识别"]]
source, target = np.meshgrid(flows.index, flows.columns, indexing="ij")
data = dict(source=source.ravel(), target=target.ravel(), values=flows.to_numpy().ravel())
pf.validate("sankey", **data)
months, count = np.unique(month, return_counts=True)
rate = np.bincount(month, weights=(status == "确认"))[1:] / count * 100
cfg = journal("壁画检测", "月份")
result = pf.plot(
    "dual_axis", x=months, left=count, right=rate, left_kind="line",
    left_label="检测量（件）", right_label="确认率（%）", right_limits=(0, 100),
    right_color="#bf5835", marker_size=5.8, line_width=2, alpha=.98, figure_size=(12, 4.6), config=cfg,
)
fig = result.figure
left, right = result.axes
fig.set_layout_engine("none")
left.set_position([.57, .15, .36, .71])
left.set_xticks(months)
left.set_ylim(0, 75)
left.set_title("B    月度检测量与确认率", pad=14)
left.yaxis.label.set_color("#197b88")
right.yaxis.label.set_color("#bf5835")
left.tick_params(axis="y", labelcolor="#197b88")
right.tick_params(axis="y", labelcolor="#bf5835")
with plt.rc_context({"font.family": left.title.get_fontfamily()}):
    ax = fig.add_axes([.09, .15, .30, .71])
    sankey_on(ax, **data, style=cfg, gap=.05, alpha=.56, node_width=.032, show_values=True)
    ax.set_title("A    壁面与检测结果", fontproperties=left.title.get_fontproperties(), pad=14, color="#18374b")
    fig.text(.09, .025, f"模拟数据    /    共 {len(month)} 件    ·    确认率 = 确认件数 ÷ 当月检测量",
             fontsize=10, color="#526d7a")
export(result, __file__)
