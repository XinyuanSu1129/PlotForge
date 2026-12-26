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
from plotforge import Canvas, Export, Frame, Plotter, Style

# 1. 生成可复现的演示数据，实际使用时替换这一段即可。
rng = np.random.default_rng(26)
x = rng.normal(12, 2, 240)
y = 0.75 * x + rng.normal(0, 1.3, len(x))
df = pd.DataFrame(dict(A=x, B=y, C=x - y, D=x + y))

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    canvas=Canvas(gradient="mist"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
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
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
