"""二维材质、渐变和表面纹理。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

from plotforge.drawing import texture

fig = pf.Drawing(980, 430, seed=17)
# spacing 控制间距，density 成反比调整间距；渐变使用小矩阵，网格批量绘制。
names = ["linear", "radial", "rough", "crack", "wave", "grid", "cross", "honeycomb"]
for i, key in enumerate(names):
    x, y = 28 + i % 4 * 240, 260 - i // 4 * 204
    c = ["#68a6a5", "#d8a36e", "#9db9c4", "#c8af90"][i % 4]
    patch = fig.rect(x, y, 201, 135, c, r=9)
    texture(fig, patch, pf.Layer(key, 135, c, key), spacing=18)
    fig.text(x + 100, y - 26, key, 15)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=230))
