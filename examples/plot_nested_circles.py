"""嵌套圆形图 · plot_nested_circles。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

result = pf.plot(
    "nested_circles", groups=np.repeat(["红色系", "蓝色系", "绿色系"], 3),
    labels="赤铁矿 朱砂 铅丹 蓝铜矿 群青 靛蓝 孔雀石 绿土 铜绿".split(),
    values=[32, 24, 18, 35, 22, 19, 28, 20, 15], show_values=True, alpha=.96, line_width=1.6,
    figure_size=(7.3, 6.4), config=pf.settings(
        preset=journal("颜料分类  ·  子圆面积表示样品数"),
        canvas=dict(palette=("#b74d38", "#3568a1", "#218272"))))
export(result, __file__)
