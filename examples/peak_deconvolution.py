"""双峰分量 · peak_deconvolution。直接运行即可在 images 目录得到同名 PNG。"""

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
x = np.linspace(0, 12, 241)
y = 5 * np.exp(-0.5 * ((x - 4) / 0.8) ** 2) + 3 * np.exp(-0.5 * ((x - 7) / 1.1) ** 2)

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
    title="双峰分量",  # 数据集名称，供标题与图例引用
    x_label="Position",  # 横轴名称和单位
    y_label="Intensity",  # 纵轴名称和单位
    data_df=pd.DataFrame(dict(x=x, y=y)),  # 单张表格，各列为测量变量
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制双峰分量。完整可选参数见包根目录 PARAMETERS.md。
p.peak_deconvolution(
    deconvolution=[4, 7],  # 各高斯分量中心的横坐标
    high=[5, 3],  # 各高斯分量峰高
    area=[4, 3.3],  # 峰宽控制量，除以峰高得到高斯标准差
    show_legend=True,  # 是否显示图例
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
