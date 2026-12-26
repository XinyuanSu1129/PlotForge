"""分层结构爆炸图与尺寸。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

from plotforge.drawing import block
from plotforge.annotations import Dimension

fig = pf.Drawing(780, 470)
# gap 是层间展开距离，分层前后的实体厚度不变。
layers = [
    pf.Layer("Base", 68, "#ccaa81", "grain", density=0.18),
    pf.Layer("Primer", 25, "#f5e8cc"),
    pf.Layer("Finish", 12, "#20787c"),
]
faces = block(fig, (232, 48), layers, width=352, depth=142, rise=0.64, gap=52)
for layer, face in zip(layers, faces):
    p = face[1].get_xy()[1]
    fig.line(p, p + [42, 0])
    fig.text(*(p + [56, 0]), layer.label, 14, ha="left")
fig.add(Dimension((63, 62), (63, 130), "68", offset=(-17, 0)))

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
