"""流程说明图与等距复制。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

fig = pf.Drawing(880, 290, gradient="sage")


def symbol(d):
    # 局部原点放在芯片中心。每次复制独立绘制，可以单独更改方向。
    d.rect(-74, -56, 148, 112, "#faf7ed", "#285965", r=10)
    d.poly([(-40, -32), (-40, 32), (40, 0)], "#297f81")


fig.symbol("a", symbol)
fig.copy_group("a", "b", scale=0.88)
fig.copy_group("a", "c")
fig.arrange(["a", "b", "c"], start=(150, 162), step=(290, 0))
fig.transform_group("b", angle=15, skew=(5, 0), zorder=20)
fig.transform_group("c", flip_x=True, scale=(1, 0.88))
for i, text in enumerate(("原始方向", "倾斜与旋转", "水平镜像")):
    fig.text(150 + i * 290, 43, text, 16)
    if i < 2:
        fig.arrow((255 + i * 290, 162), (335 + i * 290, 162))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
