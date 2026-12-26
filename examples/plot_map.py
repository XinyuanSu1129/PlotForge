"""合成地形 · plot_map。直接运行即可在 images 目录得到同名 PNG。"""

import sys
from pathlib import Path

# 从源码运行时优先导入相邻的包。No installation needed in a source checkout.
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
import numpy as np
from plotforge import Canvas, Export, Frame, Plotter, Style

# 1. 生成可复现的演示数据，实际使用时替换这一段即可。
rng = np.random.default_rng(26)
x = np.linspace(-3, 3, 85)
y = np.linspace(-2, 2, 65)
X, Y = np.meshgrid(x, y)
z = np.sin(2 * X) * np.cos(2 * Y) * np.exp(-0.15 * (X**2 + Y**2))

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    canvas=Canvas(gradient="sage"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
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
