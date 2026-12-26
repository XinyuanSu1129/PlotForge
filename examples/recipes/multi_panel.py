"""毫米网格、跨列与共享图例。直接运行生成同名 PNG。"""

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

# 边距按左、下、右、上，gap 按水平、垂直，均为 mm。
fig = pf.Layout(2, 2, width=180, height=128, margin=(16, 22, 6, 6), gap=(15, 14), style=pf.theme("journal"))
a = fig.panel(0, 0)
b = fig.panel(0, 1, sharex=a, sharey=a)
c = fig.panel(1, 0, colspan=2)
x = np.linspace(0, 6, 90)
for i, ax in enumerate((a, b, c)):
    for j, color in enumerate(("#126677", "#af593c")):
        ax.plot(x, np.cos(x * (i + 1) + j) * 0.75, color=color, label=["Control", "Test"][j], lw=1.6)
    ax.set_ylim(-1, 1.32)
fig.label_all(fontsize=11)
fig.shared_legend(loc="lower center", ncols=2)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
