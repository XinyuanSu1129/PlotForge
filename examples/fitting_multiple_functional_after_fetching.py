"""分组均值拟合 · fitting_multiple_functional_after_fetching。直接运行即可在 images 目录得到同名 PNG。"""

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
df = pd.DataFrame(rng.normal([2, 3, 5, 6, 7, 9], 0.65, (5, 6)), columns=[1, 2, 3, 4, 5, 6])


def linear(x, a, b):
    return a * x + b


# 2. 调整色序、刻度、网格和文字。色序与输入系列顺序一致。
palette = ("#225877", "#d06a43", "#239588", "#876297", "#dca138", "#539bba")
style = Style(
    canvas=Canvas(size=(8.5, 5), gradient=None, palette=palette),  # 画布与背景，size 单位为英寸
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
    title="分组均值拟合",  # 数据集名称，供标题与图例引用
    x_label="Batch",  # 横轴名称和单位
    y_label="Value",  # 纵轴名称和单位
    data_dic={"A": df, "B": df + 3},  # 用两个独立系列展示多组拟合
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制分组均值拟合。完整可选参数见包根目录 PARAMETERS.md。
p.fitting_multiple_functional_after_fetching(
    function_model=linear,  # 首个参数为自变量、其后为待估参数的函数
    fetching_method="mean",  # 聚合重复观测的方法
    show_parameter=False,  # 是否打印拟合参数
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
