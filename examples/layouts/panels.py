"""共享轴与局部放大。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing, Figure, theme
from plotforge.annotations import *
from plotforge.drawing import *


import numpy as np

x = np.linspace(0, 8, 100)
f = Figure(cols=2, sharey=True, size=(10, 4.5))  # 两面板共享纵轴
for i, y in enumerate([np.sin(x), np.cos(x)]):
    f.add_line(x, y, panel=i)
    f.add_text((0.07, 0.92), ["(a)", "(b)"][i], coordinates="axes", panel=i)
# 嵌套轴矩形采用当前面板的相对坐标，范围使用数据坐标。
sub = f.inset((0.35, 0.68, 0.32, 0.26), panel=0, xlim=(4, 5.5), ylim=(-1.06, -0.7))
f.add_line(x, np.sin(x), panel=sub, color="#b95237")
f.add(Connector((7, 0.65), (1, 0.54), panel=0, target=1, color="#bc683f", curvature=0.18))

# 导出后关闭窗口。重复运行会保留已有文件。
f.save(here.parent / "images" / (Path(__file__).stem + ".png"), dpi=170)
f.close()
