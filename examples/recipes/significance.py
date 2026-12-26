"""显著性括号和区间说明。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

from plotforge.annotations import Bracket

fig = pf.Figure(size=(5, 4), style=pf.settings(y=dict(label="Response", limits=(0, 9))))
fig.add_bar([1, 2], [4, 6], yerr=[0.5, 0.4], capsize=4, color=["#357b82", "#c37a54"], width=0.55)
fig.ax().set_xticks([1, 2], ["Control", "Test"])
# 示例 p 值仅演示排版，实际使用请替换为独立计算结果。
fig.mark(Bracket((1, 7), (2, 7), "p = 0.04", height=0.35, offset=(0, 10)))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
