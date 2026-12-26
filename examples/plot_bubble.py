"""多变量气泡 · plot_bubble。直接运行即可在 images 目录得到同名 PNG。"""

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
x = rng.normal(12, 2, 240)
y = 0.75 * x + rng.normal(0, 1.3, len(x))

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    canvas=Canvas(gradient="wheat"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="多变量气泡",  # 数据集名称，供标题与图例引用
    x_label="X",  # 横轴名称和单位
    y_label="Y",  # 纵轴名称和单位
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制多变量气泡。完整可选参数见包根目录 PARAMETERS.md。
p.plot_bubble(
    x=x[:45],  # 横坐标或网格列坐标，按采样顺序传入
    y=y[:45],  # 纵坐标或网格行坐标，与横坐标对应
    size=abs(y[:45]),  # 散点面积或尺寸变量，折线标记用 pt
    hue=x[:45] - y[:45],  # 颜色编码的连续变量，与观测一一对应
    bar_label="X − Y",  # 色条的量名与单位
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
