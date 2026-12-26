"""剖面纹理与材料分层。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

from plotforge.drawing import section

fig = pf.Drawing(740, 330, gradient="clay")
# 横剖面按自下而上顺序定义，thickness 为逻辑厚度，code 是图中短标签。
layers = [
    pf.Layer("支撑体", 95, "#bf9270", "brick", "D"),
    pf.Layer("地仗层", 53, "#d9bd95", "grain", "C"),
    pf.Layer("白灰层", 32, "#fff1d5", "fibers", "B"),
    pf.Layer("颜料层", 16, "#a34431", "solid", "A"),
]
section(fig, (42, 62), layers, length=420, vertical=False, spacing=32)
for i, layer in enumerate(reversed(layers)):
    fig.rect(545, 225 - 48 * i, 19, 19, layer.color)
    fig.text(583, 235 - 48 * i, layer.label, 15, ha="left")

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
