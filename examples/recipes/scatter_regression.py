"""散点回归、拟合方程与文字避让。直接运行生成同名 PNG。"""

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

x = np.linspace(1, 9, 26)
y = 1.5 * x + np.random.default_rng(26).normal(0, 0.8, len(x))
fig = pf.scatter(x, y, style=dict(s=35, color="#216487"), config=dict(y=dict(limits=(-1, 18))))
ax = fig.axes[0]
# 仅用原始点求系数，透明的观测线作为定位引用。
fig.register("raw", ax.plot(x, y, ls="none")[0])
ax.plot(x, np.polyval(np.polyfit(x, y, 1), x), color="#a85235", lw=1.5)
fig.add_fit_label("raw", digits=2)
labels = [fig.add_text((x[i], y[i]), str(i + 1), fontsize=10, offset=(0, 6)) for i in (9, 10, 11, 12, 13)]
# 只处理这五个标签，候选次数有上限。返回未解决项，必要时手动偏移。
print(fig.avoid_overlap(labels, avoid_data=True, keep_inside=True, max_iterations=30))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
