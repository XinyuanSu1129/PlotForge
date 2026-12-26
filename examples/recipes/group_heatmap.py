"""多分组相关性热图与共享色标。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

rng = np.random.default_rng(535)
result = pf.Figure(1, 3, size=(11, 4.2), style=journal("不同阶段的相关结构"))
for k, ax in enumerate(result.axes):
    base = rng.normal(size=(90, 1))
    x = rng.normal(size=(90, 6)) + base * np.roll([2, 1.5, 1, 0, -1, -2], k)
    m = ax.imshow(np.corrcoef(x.T), cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(6), list("ABCDEF"))
    ax.set_yticks(range(6), list("ABCDEF"))
    ax.set_title(["初期", "中期", "末期"][k])
result.figure.colorbar(m, ax=result.axes, shrink=.7, label="Pearson r")
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
print(pf.check_quality(result.figure)["issues"])
result.close()
