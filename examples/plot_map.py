"""合成地形 · plot_map。直接运行即可在 images 目录得到同名 PNG。"""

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
x = np.linspace(-3, 3, 85)
y = np.linspace(-2, 2, 65)
X, Y = np.meshgrid(x, y)
z = np.sin(2 * X) * np.cos(2 * Y) * np.exp(-0.15 * (X**2 + Y**2))

# 2. 调整色序、刻度、网格和文字。色序与输入系列顺序一致。
palette = ("#225877", "#d06a43", "#239588", "#876297", "#dca138", "#539bba")
style = Style(
    title="合成地形示意（非实测）",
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
    title="合成地形",  # 数据集名称，供标题与图例引用
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制合成地形。完整可选参数见包根目录 PARAMETERS.md。
p.plot_map(
    map_tif=z,  # 北向上的二维高程矩阵或 GeoTIFF 路径
    lon_range=(90, 96),  # 左右经度范围
    lat_range=(30, 34),  # 上下纬度范围
    map_width=8,  # 地图宽度，单位英寸
    show_coordinates=True,  # 是否显示经纬度刻度
    reinforce_rivers=False,  # 是否加载并绘制河流矢量层
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
