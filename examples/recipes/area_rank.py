"""面积走势与末期排名。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

x = np.arange(1, 13)
values = np.array([12 + 6 * np.sin(x / 2), 7 + .95 * x, 22 - 1.4 * x])
names = np.array(["红色系", "蓝色系", "绿色系"])
order = np.argsort(-values[:, -1])
result = pf.plot("stackarea", x=x, values=values[order], labels=names[order],
                 alpha=.86, config=journal("月度检测量  ·  色带自下而上按末月排名", "月份", "总质量（g）"))
ax = result.axes[0]
ax.set_xlim(1, 14)
ax.set_xticks(x)
for i, y in enumerate(np.cumsum(values[order,-1]) - values[order,-1] / 2):
    ax.text(12.15, y, f"{i+1}  {names[order[i]]}", va="center", fontproperties=ax.xaxis.label.get_fontproperties())
if ax.get_legend():
    ax.get_legend().remove()
export(result, __file__)
