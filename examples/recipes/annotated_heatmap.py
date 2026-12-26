"""综合类热图与样品分组条。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

from matplotlib.colors import ListedColormap

rng = np.random.default_rng(121)
data = rng.normal(0, .64, (7, 24))
for i in range(3):
    data[2*i:2*i+2, i*8:i*8+8] += 1.8
z = (data - data.mean(axis=1, keepdims=True)) / data.std(axis=1, keepdims=True)
result = pf.Figure(2, 1, heights=[1, 10], sharex=True, size=(10, 5.1), style=journal("光谱特征  ·  行标准化"))
top, ax = result.axes
top.imshow(np.repeat([[0, 1, 2]], 8, axis=1), cmap=ListedColormap(["#246e79", "#ac5035", "#6a5194"]), aspect="auto")
top.set_yticks([])
for i, label in enumerate("ABC"):
    top.text(i * 8 + 3.5, 0, f"组 {label}", ha="center", va="center", color="white")
mesh = ax.imshow(z, aspect="auto", cmap="RdBu_r", vmin=-3, vmax=3)
ax.set_yticks(range(7), [f"F{i:02}" for i in range(1, 8)])
ax.set_xticks(range(24), range(1, 25))
ax.set_xlabel("样品编号")
result.figure.colorbar(mesh, ax=result.axes, label="Z", shrink=.8)
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
print(pf.check_quality(result.figure)["issues"])
result.close()
