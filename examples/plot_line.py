"""年度变化 · plot_line。直接运行即可在 images 目录得到同名 PNG。"""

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
x = np.arange(2016, 2026)
y = np.array([24, 31, 31, 34, 40, 41, 37, 36, 34, 29])

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    title="2016–2025 年收录文献数（n = 336）",  # 整幅图标题
    canvas=Canvas(size=(10.5, 5), gradient="sage"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="年度变化",  # 数据集名称，供标题与图例引用
    x_label="年份",  # 横轴名称和单位
    y_label="收录文献数（篇）",  # 纵轴名称和单位
    data_df=pd.DataFrame(dict(x=x, y=y)),  # 单张表格，各列为测量变量
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制年度变化。完整可选参数见包根目录 PARAMETERS.md。
p.plot_line(
    line_color="#235587",  # 曲线颜色
    line_width=2,  # 折线宽度，单位 pt
    marker="o",  # 数据点的标记形状
    marker_size=6,  # 标记直径，单位 pt
    value_labels=True,  # 是否逐点显示数值
    value_format="{:.0f}",  # 大括号格式模板，这里显示整数
    y_min=20,  # 纵轴下限
    y_max=48,  # 纵轴上限，预留文字空间
    custom_xticks=x,  # 使用指定的横轴刻度
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
