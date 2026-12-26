"""螺旋轨迹 · plot_trajectory3d。直接运行即可在 images 目录得到同名 PNG。"""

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
t = np.linspace(0, 5 * np.pi, 170)

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    canvas=Canvas(gradient="wheat"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="螺旋轨迹",  # 数据集名称，供标题与图例引用
    x_label="X",  # 横轴名称和单位
    y_label="Y",  # 纵轴名称和单位
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制螺旋轨迹。完整可选参数见包根目录 PARAMETERS.md。
p.plot_trajectory3d(
    x=np.cos(t),  # 横坐标或网格列坐标，按采样顺序传入
    y=np.sin(t),  # 纵坐标或网格行坐标，与横坐标对应
    z=t,  # 高度值，网格行对应 y、列对应 x
    mark_ends=True,  # 是否区分起点与终点
    linewidth=2,  # 图形主体的线宽，单位 pt
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
