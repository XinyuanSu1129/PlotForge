"""已有图添加渐变 · change_imshow。新图可使用 Canvas.gradient。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from plotforge import Canvas, Export, Plotter, Style, font_context, apply_fonts

# 使用单独的底图工具时，明确关闭自动渐变，避免叠色。
p = Plotter(
    show=False, style=Style(canvas=Canvas(gradient=None), export=Export(dpi=240, name="change_imshow"))
)
fig, ax = plt.subplots(figsize=(8, 4))
import numpy as np

time = np.linspace(0, 8, 240)
for tau, color in [(1.2, "#b04c32"), (2.8, "#176674"), (5.6, "#434973")]:
    ax.plot(time, 1 - np.exp(-time / tau), color=color, lw=2.2, label=f"τ = {tau} s")
ax.set(xlabel="Time (s)", ylabel="Fraction", ylim=(0, 1.05))
ax.legend(loc="lower right", frameon=False)
p.change_imshow(
    background_color="Oranges",  # Matplotlib 连续色图名称
    background_transparency=0.17,  # 控制底色与白底的混合比例
    show_in_one=False,  # 自动沿用当前轴范围，True 时手动给出以下四个边界
    x_min=None,
    x_max=None,  # 左、右边界
    y_min=None,
    y_max=None,  # 下、上边界
)
from plotforge.style import decorate

decorate(fig, p.style, p.family)
path = here / "images" / "change_imshow.png"
path.parent.mkdir(exist_ok=True)
i = 0
while path.exists():
    i += 1
    path = path.with_name(f"change_imshow_{i}.png")
with font_context():
    apply_fonts(fig)
    fig.savefig(path, dpi=240, bbox_inches="tight")
plt.close(fig)
print(path)
