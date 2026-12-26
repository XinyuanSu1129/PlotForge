"""富集蓝粉。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing, Figure, theme
from plotforge.annotations import *
from plotforge.drawing import *

# 画布用逻辑单位定位，100 单位对应 1 英寸。固定随机种子使颗粒可复现。
d = Drawing(320, 230, seed=26)
# 两只 dish 的 colors 控制颗粒组成，count 控制颗粒数。可从 drawing/panels.py 复制组件组合后单独调整。
with d.group("separation", origin=(0, 0), scale=1):  # 左下角、整体缩放
    separation(d)

# SVG 保留矢量路径适合 PPT，PDF 用于印刷，PNG 用于快速预览。
for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / (Path(__file__).stem + "." + fmt), dpi=280, transparent=True)
