"""局部放大与坐标变换。直接运行生成同名 PNG。"""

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

x = np.linspace(0, 10, 240)
fig = pf.line(
    x, np.sin(x * 6) * np.exp(-x * 0.35), config=dict(canvas=dict(size=(8, 4)), y=dict(limits=(-1, 1.2)))
)
# bounds 为轴内左下、宽和高。xlim、ylim 为待放大的原始数据区间。
fig.add_inset((6, 8), (-0.14, 0.14), bounds=(0.59, 0.66, 0.36, 0.29))
fig.add_text((0.05, 0.93), "A", coordinates="axes", name="id", fontweight="bold")
fig.move("id", dx=1, unit="mm")

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
