"""检索、校验与论文折线图。直接运行生成同名 PNG。"""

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

# 查询不创建画布。结构和变量是硬筛选，关键词对结果排序。
# M 为矩阵图，I、G、S 分别检索图像、说明图、三维场景示例。
print({key: pf.search(variables=key)[:3] for key in ("M", "I", "G", "S")})
print(pf.search("折线图", variables=["X", "Y"]))
print(pf.example_paths("line"), pf.parameters("line")["style"], pf.defaults("line")["config"]["frame"])
x = np.arange(7)
y = [0.14, 0.26, 0.44, 0.62, 0.71, 0.75, 0.76]
# 主题仅影响后续图。退出前恢复，避免修改其他脚本的风格。
previous = pf.use_style("publication")
try:
    config = pf.settings(
        x=dict(label="Time (h)", step=1),
        y=dict(label="Fraction", limits=(0, 1)),
        frame=dict(grid_alpha=0.15),
        canvas=dict(size=(6.6, 4)),
    )
    style = dict(color="#aa5034", linewidth=2, marker="o", markersize=6)
    pf.validate("line", x, y, style=style, config=config)
    fig = pf.line(x, y, style=style, config=config)
    # 命名后可以单独调整，不重画曲线。offset 的单位是 pt。
    fig.register("series", fig.axes[0].lines[0])
    fig.add_text(text="Plateau", anchor="series.max", offset=(-28, 18))
    fig.add_circle((3, 0.62), 7, mode="points", name="area", color="#30757d")
    fig.update("area", markersize=19)
    fig.move("area", dx=0.01)
    fig.add_arrow((1.8, 0.82), (2.85, 0.69), curvature=0.12)
    fig.add_text((1.65, 0.86), "Stage II", name="temp")
    fig.remove("temp")
    fig.add_text((1.65, 0.86), "Transition")
    print(fig.preview(dpi=80).size)
finally:
    pf.use_style(previous)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
