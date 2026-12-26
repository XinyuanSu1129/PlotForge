"""共享色标与自由嵌套布局。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf
import numpy as np

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

# 两个矩阵共用色域。色标框与插图框采用同一物理单位 cm。
fig = pf.Layout(
    1, 2, width=18, height=9, unit="cm", margin=(1.2, 1.1, 2.8, 0.7), gap=1.1, style=pf.theme("journal")
)
y, x = np.mgrid[-2:2:90j, -2:2:90j]
for i in (0, 1):
    ax = fig.panel(0, i)
    m = ax.imshow(
        np.exp(-((x - 0.45 * i) ** 2 + (y + 0.4 * i) ** 2) * (1 + i)),
        extent=(-2, 2, -2, 2),
        vmin=0,
        vmax=1,
        cmap="viridis",
        origin="lower",
    )
fig.label_all(color="white", fontsize=11)
fig.shared_colorbar(m, (15.8, 1.5, 0.27, 6.2), label="Fraction")
# 独立的坐标轴可自由嵌在另一个面板上，仍保留矢量曲线。
small = fig.panel(bounds=(9.1, 1.85, 2.1, 1.15))
small.plot(x[45], m.get_array()[45], color="#ad5d40")
small.set(xticks=[], yticks=[])

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
