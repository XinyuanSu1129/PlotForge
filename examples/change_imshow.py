"""向已有坐标轴添加渐变。新图更推荐统一用 Canvas.gradient。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from plotforge import Canvas, Export, Plotter, Style

# 使用单独的底图工具时，明确关闭自动渐变，避免叠色。
p = Plotter(show=False, style=Style(canvas=Canvas(gradient=None), export=Export(dpi=160, name="change_imshow")))
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot([0, 1, 2, 3], [2, 5, 4, 7], color="#235587", lw=2)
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
fig.savefig(path, dpi=160, bbox_inches="tight")
plt.close(fig)
print(path)
