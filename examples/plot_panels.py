"""四组测量 · plot_panels。直接运行即可在 images 目录得到同名 PNG。"""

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
x = np.arange(1, 11)
y = np.array([24, 31, 31, 34, 40, 41, 37, 36, 34, 29])
values = np.array([y, 50 - y, np.sqrt(y), y * 0.6])

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    canvas=Canvas(gradient="clay"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="四组测量",  # 数据集名称，供标题与图例引用
    x_label="Time",  # 横轴名称和单位
    y_label="Value",  # 纵轴名称和单位
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制四组测量。完整可选参数见包根目录 PARAMETERS.md。
p.plot_panels(
    x=x,  # 横坐标或网格列坐标，按采样顺序传入
    values=values,  # 观测值或数值矩阵，分组图中每行一个系列
    errors=0.04 * values,  # 与数据同形的误差数组
    titles=["A", "B", "C", "D"],  # 各面板标题，按先行后列排列
    columns=2,  # 子图列数或矩阵列标签，曲面图中为列采样上限
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
