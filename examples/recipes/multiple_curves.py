"""多曲线交点与阈值标注。直接运行生成同名 PNG。"""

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

x = np.linspace(0, 6, 100)
fig = pf.Figure(size=(7, 4))
# 给两条曲线分别命名。交点使用线性插值，不延伸到数据外部。
for name, y, c in [("A", np.exp(-x / 2), "#277b80"), ("B", 0.72 * (1 - np.exp(-x / 2)), "#ab543e")]:
    fig.register(name, fig.add_line(x, y, color=c, lw=2, label=name))
fig.set_axes(xlabel="Time (s)", ylabel="Response", ylim=(0, 1.1))
fig.set_background(pf.contrast_gradient("#277b80"), angle=45)
fig.set_legend(loc="upper right", ncols=2)
for point in fig.crossings("A", "B"):
    fig.add_circle(point, 7, mode="points")
    fig.add_text(point, "A = B", offset=(0, 19))
# 数字代表水平阈值，返回所有交点的二维坐标。
print(fig.crossings("A", 0.5))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
