"""断轴与共享横轴。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

fig = pf.Figure(rows=2, size=(6, 4), sharex=True, heights=(1, 2))
# 两轴使用相同数据，断口外的区间明确排除。
for panel in (0, 1):
    fig.add_bar(["A", "B", "C", "D"], [2, 3, 5, 35], panel=panel, color="#26777d", width=0.55)
fig.break_y((0, 7), (32, 37))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
