"""多轨环形热图与互作连线。等距模拟特征，非实际基因组坐标。"""

import sys
from pathlib import Path
import numpy as np
from matplotlib import colormaps
from matplotlib.patches import Wedge
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

rng = np.random.default_rng(209)
profiles = rng.normal(size=(3, 24))
profiles += np.sin(np.arange(24) * np.pi / 6)
# 三圈模拟观测与独立的连接权重，不从三个观测估计相关性。
weights = np.triu(rng.uniform(size=(24, 24)), 1)
result = pf.plot("network", values=weights + weights.T, circular=True,
                 labels=[f"{i:02}" for i in range(1, 25)], groups=np.repeat(range(4), 6),
                 threshold=.935, line_color="#625580", line_width=2.2, alpha=.58,
                 figure_size=(8, 6.7), config=journal("三层观测与特征互作  ·  由内向外为 T1 至 T3"))
ax = result.axes[0]
norm = Normalize(-3, 3)
palette = colormaps["RdBu_r"]
for i, row in enumerate(profiles):
    for j, value in enumerate(row):
        angle = 90 - j * 15
        ax.add_patch(Wedge((0, 0), .74 + .085 * i, angle - 7.3, angle + 7.3,
                           width=.08, color=palette(norm(value)), linewidth=0, zorder=2))
bar = result.figure.colorbar(ScalarMappable(norm=norm, cmap=palette), ax=ax, shrink=.64)
bar.set_label("Signal (a.u.)")
export(result, __file__)
