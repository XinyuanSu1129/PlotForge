"""多变量气泡 · plot_bubble。直接运行即可在 images 目录得到同名 PNG。"""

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
x = rng.normal(12, 2, 240)
y = 0.75 * x + rng.normal(0, 1.3, len(x))

# 2. 调整色序、刻度、网格和文字。色序与输入系列顺序一致。
palette = ("#225877", "#d06a43", "#239588", "#876297", "#dca138", "#539bba")
style = Style(
    title="孔隙率变化（气泡面积表示样本量）",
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
    title="多变量气泡",  # 数据集名称，供标题与图例引用
    x_label="处理前孔隙率（%）",  # 横轴名称和单位
    y_label="处理后孔隙率（%）",  # 纵轴名称和单位
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制多变量气泡。完整可选参数见包根目录 PARAMETERS.md。
p.plot_bubble(
    x=x[:45],  # 横坐标或网格列坐标，按采样顺序传入
    y=y[:45],  # 纵坐标或网格行坐标，与横坐标对应
    size=rng.integers(5, 90, 45),  # 散点面积或尺寸变量，折线标记用 pt
    hue=x[:45] - y[:45],  # 颜色编码的连续变量，与观测一一对应
    bar_label="处理前 − 处理后（百分点）",  # 色条的量名与单位
    cmap="viridis",
    max_area=460,
    alpha=0.78,
    edgecolor="white",
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
