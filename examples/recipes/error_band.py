"""带误差带的多组折线图。直接运行生成同名 PNG。"""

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

x = np.linspace(0, 10, 80)
fig = pf.Figure(size=(7, 4), style=pf.settings(preset="publication", legend=dict(visible=True)))
# 每一组显式提供上下界。阴影是示意误差范围，没有统计推断。
for i, c in enumerate(("#236282", "#b5513a")):
    y = np.sin(x * 0.7 + i * 0.6) + i * 0.7
    err = 0.13 + 0.1 * np.cos(x) ** 2
    fig.add_band(x, y - err, y + err, color=c, alpha=0.18)
    fig.add_line(x, y, color=c, label="AB"[i], lw=2)
fig.ax().set(xlabel="Time (s)", ylabel="Signal")

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
