"""实验装置组合与引线。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

from plotforge.drawing import mortar, sieve, dish

fig = pf.Drawing(910, 330)
# 使用局部坐标预排版，再整体移动，不重新生成颗粒。
with fig.group("equipment", origin=(0, 20)):
    mortar(fig, (159, 119), scale=1.13)
    sieve(fig, (460, 163), scale=0.93)
    dish(fig, (752, 109), width=200)
fig.transform_group("equipment", dy=8)
for i, word in enumerate(("研钵", "筛网", "收集皿")):
    fig.text(159 + i * 297, 39, word, 16)
    if i < 2:
        fig.arrow((281 + i * 297, 163), (324 + i * 297, 163))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
