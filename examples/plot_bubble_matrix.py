"""五个时段的研究方向 · plot_bubble_matrix。直接运行即可在 images 目录得到同名 PNG。"""

import sys
from pathlib import Path

# 从源码运行时优先导入相邻的包。No installation needed in a source checkout.
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
import numpy as np
from plotforge import Canvas, Export, Frame, Legend, Plotter, Style, Type

# 1. 生成可复现的演示数据，实际使用时替换这一段即可。
rng = np.random.default_rng(26)
matrix = rng.integers(1, 26, (6, 5))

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
    title="五个时段的研究方向",  # 数据集名称，供标题与图例引用
    x_label="年份区间",  # 横轴名称和单位
    y_label="研究方向",  # 纵轴名称和单位
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制五个时段的研究方向。完整可选参数见包根目录 PARAMETERS.md。
p.plot_bubble_matrix(
    values=matrix,  # 观测值或数值矩阵，分组图中每行一个系列
    rows=["材料", "历史", "工艺", "艺术", "保护", "考古"],  # 行标签或曲面行采样上限
    columns=[
        "2016–17",
        "2018–19",
        "2020–21",
        "2022–23",
        "2024–25",
    ],  # 子图列数或矩阵列标签，曲面图中为列采样上限
    bar_label="文献数（篇）",  # 色条的量名与单位
    max_area=520,  # 最大气泡面积，单位 pt²
    cmap="YlGnBu",
    annotate=True,
    vmin=0,
    vmax=26,
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
