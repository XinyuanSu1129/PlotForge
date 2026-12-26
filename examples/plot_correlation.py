"""相关矩阵 · plot_correlation。直接运行即可在 images 目录得到同名 PNG。"""

import sys
from pathlib import Path

# 从源码运行时优先导入相邻的包。No installation needed in a source checkout.
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
from plotforge import Canvas, Export, Frame, Legend, Plotter, Style, Type

# 1. 生成可复现的演示数据，实际使用时替换这一段即可。
rng = np.random.default_rng(26)
x = rng.normal(12, 2, 240)
y = 0.75 * x + rng.normal(0, 1.3, len(x))
df = pd.DataFrame(
    {
        "孔隙率": x,
        "吸水率": y,
        "密度": 3 - x / 10 + rng.normal(0, 0.12, x.size),
        "强度": 32 - y + rng.normal(0, 2, x.size),
        "粒径": rng.lognormal(1, 0.4, x.size),
        "渗透率": np.exp(y / 8) + rng.normal(0, 0.5, x.size),
    }
)

# 2. 调整色序、刻度、网格和文字。色序与输入系列顺序一致。
palette = ("#225877", "#d06a43", "#239588", "#876297", "#dca138", "#539bba")
style = Style(
    canvas=Canvas(gradient=None, palette=palette),  # 画布与背景，size 单位为英寸
    frame=Frame(
        direction="out",
        top=False,
        right=False,
        length=3.5,
        border=0.8,
        color="#4a6270",
        grid_axis="y",
        grid_color="#7f99a8",
        grid_alpha=0.24,
    ),
    font=Type(title=16, label=14, tick=12, legend=11, weight="normal", color="#193648"),
    legend=Legend(frame=False, handle=1.6, spacing=0.6),
    export=Export(dpi=240, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="相关矩阵",  # 数据集名称，供标题与图例引用
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制相关矩阵。完整可选参数见包根目录 PARAMETERS.md。
p.plot_correlation(
    data=df,  # 每列一个变量的数值表
    method="pearson",  # 相关系数或聚类的计算方法
    triangle="lower",  # 显示上三角、下三角或完整矩阵
    annotate=True,  # 是否显示每个单元的数值
    fmt=".2f",
    cmap="RdBu_r",
    square=True,
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
