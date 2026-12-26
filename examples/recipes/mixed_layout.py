"""图片、SVG、三维成图与数据混排。直接运行生成同名 PNG。"""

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

# 只读已有三维 PNG，不启动渲染进程。SVG 可选 resvg-py，未安装时用同名 PNG。
fig = pf.Layout(2, 2, width=210, height=144, margin=(14, 15, 6, 8), gap=(10, 10), style=pf.theme("journal"))
images = here.parent / "images"
try:
    fig.place(images / "blocks.svg", 0, 0, dpi=150)
except ImportError:
    fig.place(images / "blocks.png", 0, 0)
fig.place(images / "solid_3d.png", 0, 1)
ax = fig.panel(1, 0, colspan=2)
x = np.linspace(0, 18, 201)
ax.plot(x, np.sin(x) * np.exp(-x / 6), color="#176673", lw=1.8)
ax.set(xlabel="Time (s)", ylabel="Response", ylim=(-0.7, 1.15))
fig.label_all(position=(0.015, 0.98), fontsize=12)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
