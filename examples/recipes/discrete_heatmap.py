"""离散型热图与分组注释。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

rng = np.random.default_rng(308)
a = rng.choice(4, (8, 14), p=[.38, .28, .22, .12])
colors = ["#eff3f2", "#78bfb1", "#296586", "#d57d4d"]
result = pf.Figure(size=(9, 4.9), style=journal("矿物检出等级  ·  逐件样品"))
ax = result.ax()
ax.pcolormesh(a, cmap=ListedColormap(colors), vmin=-.5, vmax=3.5, edgecolors="white", linewidth=1.4)
ax.set_xticks(np.arange(14) + .5, [f"S{i+1}" for i in range(14)])
ax.set_yticks(np.arange(8) + .5, "石英 方解石 石膏 赤铁矿 磁铁矿 绿泥石 长石 白云母".split())
ax.set_ylim(8, 0)
ax.legend(handles=[Patch(color=c, label=l) for c,l in zip(colors, ["未检出", "弱", "中", "强"])],
          ncol=4, loc="upper center", bbox_to_anchor=(.5, -.09))
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
print(pf.check_quality(result.figure)["issues"])
result.close()
