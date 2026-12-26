"""估计值与区间 · plot_forest。直接运行即可在 images 目录得到同名 PNG。"""

import sys
from pathlib import Path

# 从源码运行时优先导入相邻的包。No installation needed in a source checkout.
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Canvas, Export, Frame, Legend, Plotter, Style, Type

# 1. 生成可复现的演示数据，实际使用时替换这一段即可。
labels = ["试验一", "试验二", "试验三", "试验四", "试验五"]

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
        grid_axis="x",
        grid_color="#7f99a8",
        grid_alpha=0.24,
    ),
    font=Type(title=16, label=14, tick=12, legend=11, weight="normal", color="#193648"),
    legend=Legend(frame=False, handle=1.6, spacing=0.6),
    export=Export(dpi=240, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="估计值与区间",  # 数据集名称，供标题与图例引用
    x_label="效应量",  # 横轴名称和单位
    y_label="组别",  # 纵轴名称和单位
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制估计值与区间。完整可选参数见包根目录 PARAMETERS.md。
p.plot_forest(
    labels=labels,  # 与数据按位置对应的类别名称
    estimate=[1, 2, -1, 0.2, 1.3],  # 逐组的点估计
    lower=[0.3, 1, -1.5, -0.4, 0.6],  # 区间下端点，使用原始量纲
    upper=[1.6, 3, 0.2, 0.9, 2],  # 区间上端点，使用原始量纲
    reference=0,  # 参考线的数值位置
    marker="D",
    size=7,
    linewidth=1.8,
    capsize=4,
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
