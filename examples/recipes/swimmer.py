"""游泳图与事件标记。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

start = np.array([0, 2, 0, 6, 4, 8, 2, 1])
end = np.array([28, 27, 23, 22, 20, 19, 14, 9])
result = pf.plot("timeline", labels=[f"S{i:02}" for i in range(1, 9)], start=start, end=end,
                 height=.48, config=journal("试件追踪  ·  首次观测与复测", "时间（周）", "样品"))
ax = result.axes[0]
for marker, color, label, t in [("D", "#f1a343", "首次变色", [4, 6, 7, 10, 8, 11, 9, 5]),
                                 ("o", "#ae4762", "复测", [16, 24, 13, 19, 15, 17, 12, 8])]:
    ax.scatter(t, np.arange(8), marker=marker, color=color, s=64, edgecolors="white", zorder=5, label=label)
ax.legend(loc="lower right", frameon=False, prop=ax.yaxis.label.get_fontproperties())
export(result, __file__)
