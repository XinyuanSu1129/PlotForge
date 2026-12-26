"""海报与主题对照。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

# 各主题先按自身字号、尺寸绘制，再以快照统一排版。
fig = pf.Layout(2, 2, width=242, height=158, gap=5, margin=4, style=pf.theme("journal"))
for i, key in enumerate(("publication", "poster", "illustration", "monochrome")):
    s = pf.settings(preset=key, title=key, x=dict(label="Time (s)"), y=dict(label="Signal"))
    chart = pf.line(
        range(11),
        [1, 1.2, 2.5, 5, 7, 6.4, 4, 3.1, 2.6, 2.3, 2.2],
        config=s,
        style=dict(color=s.canvas.palette[0], linewidth=2, marker="o"),
    )
    fig.place(chart, i // 2, i % 2, dpi=210)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
