"""分支流程。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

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
d = Drawing(660, 260, seed=26)

# 节点中心、文字、尺寸、填充与圆角均可调整。连线端点设在边界外。
for center, title in [
    ((95, 130), "原始样品"),
    ((320, 201), "粗颗粒"),
    ((320, 59), "细颗粒"),
    ((558, 130), "对比分析"),
]:
    node(d, center, title, width=134, height=52, face="#eef5f4", radius=8)
for start, end in [
    ((165, 130), (248, 201)),
    ((165, 130), (248, 59)),
    ((391, 201), (487, 130)),
    ((391, 59), (487, 130)),
]:
    d.arrow(start, end, size=12)
d.text(205, 130, "筛分", 11)

# SVG 保留矢量路径适合 PPT，PDF 用于印刷，PNG 用于快速预览。
for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / (Path(__file__).stem + "." + fmt), dpi=280, transparent=True)
