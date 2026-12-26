"""分组小提琴 · plot_violin。直接运行即可在 images 目录得到同名 PNG。"""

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
groups = {k: rng.normal(mu, sd, 55) for k, mu, sd in [("A", 4, 0.8), ("B", 6, 1), ("C", 5, 0.65), ("D", 7, 0.9)]}

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    canvas=Canvas(size=(8.5, 5), gradient="peach"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="分组小提琴",  # 数据集名称，供标题与图例引用
    x_label="组别",  # 横轴名称和单位
    y_label="测量值",  # 纵轴名称和单位
    data_df=pd.DataFrame(groups),  # 单张表格，各列为测量变量
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制分组小提琴。完整可选参数见包根目录 PARAMETERS.md。
p.plot_violin(
    show_grid=True,  # 是否显示网格
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
