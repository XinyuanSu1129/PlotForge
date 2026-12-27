"""自由路径与标注。运行后在 examples/images 中生成同名图，重复运行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
from plotforge import Drawing
from plotforge.annotations import Angle, Arc, Arrow, Circle, Dimension, Sector, Text

# 画布用逻辑单位定位，100 单位对应 1 英寸。固定随机种子使颗粒可复现。
d = Drawing(370, 260, seed=26)

# 轮廓采用三次贝塞尔曲线。1 移动，4 连续三个点表示两个控制点和终点。
p = d.path(
    [(41, 80), (58, 250), (158, 245), (193, 120), (222, 10), (114, 60), (41, 80)],
    [1, 4, 4, 4, 4, 4, 4],
    "#bedcd6",
    "#205e62",
    1.6,
)
d.grains(p, 230, ["#4e948f", "#fff2c9"], size=(1, 4))  # 以轮廓为裁剪边界
d.add(
    Circle((137, 139), 33, linestyle="--"),  # 使用逻辑半径
    Arrow((254, 190), (165, 158), curvature=0.22),  # 可弯曲的引导线
    Text((266, 204), "颗粒富集区", fontsize=14),
    Dimension((42, 16), (199, 16), "样品宽度", offset=(0, 10)),
)
# 用同一轮廓上的点标出观测扇区，角度以水平方向为起点。
with d.group("角度", origin=(187, 92)):
    d.add(
        Sector((0, 0), 95, 0, 45, facecolor="#f6ddbb", edgecolor="#ad6a32"),
        Angle((0, 0), 43, 0, 45),
        Arc((0, 0), 214, 214, theta2=45, linestyle=":"),
    )

# SVG 保留矢量路径适合 PPT，PDF 用于印刷，PNG 用于快速预览。
for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / (Path(__file__).stem + "." + fmt), dpi=280, transparent=True)
