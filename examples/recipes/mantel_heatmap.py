"""Mantel 检验热图与距离关联。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal

from scipy.spatial.distance import pdist, squareform
from matplotlib.patches import FancyArrowPatch

rng = np.random.default_rng(820)
x = rng.normal(size=(35, 6))
y = np.column_stack([x[:, 0], x[:, 3]]) + rng.normal(0, .45, (35, 2))
names = ["温度", "光照", "厚度", "湿度", "粒径", "孔隙"]
# 同一批样品，用置换样品顺序保持距离矩阵内部依赖。检验双侧，显示六次比较的原始 p。
base = squareform(pdist(y))
tri = np.triu_indices(len(y), 1)
perms = [rng.permutation(len(y)) for _ in range(999)]
dist = np.stack([base[np.ix_(p, p)][tri] for p in [np.arange(len(y)), *perms]])
dist -= dist.mean(axis=1, keepdims=True)
dist /= np.linalg.norm(dist, axis=1, keepdims=True)
result = pf.Figure(style=journal("环境因子相关与色差距离  ·  Mantel 双侧置换"), size=(9, 5.2))
ax = result.ax()
m = ax.imshow(np.ma.array(np.corrcoef(x.T), mask=np.triu(np.ones((6, 6)), 1)),
              cmap="RdBu_r", vmin=-1, vmax=1)
# 列名直接标在数值上方，保留未校正 p 的含义。
positions = (8.4, 9.95, 11.65)
for x_pos, label in zip(positions, ("因子", "Mantel r", "原始 p")):
    ax.text(x_pos, -.87, label, ha="center", va="center", fontsize=11, weight="bold")
for i, name in enumerate(names):
    d = pdist(x[:, [i]])
    d -= d.mean()
    r = dist @ (d / np.linalg.norm(d))
    p = (1 + np.sum(abs(r[1:]) >= abs(r[0]))) / len(r)
    color = "#bd4d2a" if p < .05 else "#8098a7"
    ax.add_patch(FancyArrowPatch((i+.46, i-.42), (7.5, .3), connectionstyle="arc3,rad=.12",
                                 lw=.8 + abs(r[0])*6, color=color))
    for x_pos, value in zip(positions, (name, f"{r[0]:+.2f}", f"{p:.3f}")):
        ax.text(x_pos, i, value, ha="center", va="center", fontsize=11,
                color="#a43f24" if p < .05 else "#425f73")
ax.text(7.5, -.1, "色差", ha="center")
ax.set_xticks(range(6), names)
ax.set_yticks(range(6), names)
ax.set(xlim=(-.5, 12.5), ylim=(5.6, -1.35))
result.figure.colorbar(m, ax=ax, label="Pearson r", shrink=.78)
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
print(pf.check_quality(result.figure)["issues"])
result.close()
