"""对角线热图与距离分层。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

rng = np.random.default_rng(20)
samples = rng.normal(size=(120, 16))
samples[:, 1:] += samples[:, :-1] * 1.4
for i in range(4):
    samples[:, 4*i:4*i+4] += rng.normal(0, 1.3, (120, 1))
matrix = np.corrcoef(samples.T)
# 旋转单元边界并仅显示严格上三角，两个样本编号在水平轴上对称展开。
r, c = np.mgrid[-.5:16.5, -.5:16.5]
result = pf.Figure(size=(9, 4.6), style=journal("相邻测点与分区相关性", "测点编号"))
ax = result.ax()
m = ax.pcolormesh((c+r)/2, (c-r)/2, np.ma.array(matrix, mask=np.tri(16)),
                  cmap="RdBu_r", vmin=-1, vmax=1, edgecolors="white", linewidth=.8)
ax.set(xticks=range(16), yticks=[], ylim=(0, 8), aspect="equal")
ax.set_xticklabels(range(1, 17))
result.figure.colorbar(m, ax=ax, label="Pearson r", shrink=.74)
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
print(pf.check_quality(result.figure)["issues"])
result.close()
