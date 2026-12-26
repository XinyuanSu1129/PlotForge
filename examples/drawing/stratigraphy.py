"""地层柱状图与粒度剖面。模拟钻孔，层界和粒度使用同一深度轴。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge import Drawing

d = Drawing(880, 540, seed=9)
# 自上而下列出底界深度（cm）、岩性、底色、颗粒半径范围。
layers = [
    (24, "表土", "#ac8564", (1, 3)),
    (66, "粉砂", "#edd399", (0.4, 1.2)),
    (92, "黏土", "#92b8b1", (0.3, 0.6)),
    (140, "含砾粗砂", "#dbb48c", (2, 8)),
    (160, "细砂", "#f3ddba", (0.8, 2.1)),
]
diameter = [94, 82, 70, 36, 39, 32, 31, 22, 8, 13, 151, 169, 210, 185, 126, 92, 80]


def height(depth):
    return 450 - depth * 2.5


for x, title in [(90, "深度 / cm"), (241, "岩芯"), (426, "岩性"), (662, "中值粒径 / μm")]:
    d.text(x, 505, title, 15, fontweight="bold")
for i in range(0, 161, 20):
    d.text(99, height(i), str(i), 11, ha="right")
    d.line((112, height(i)), (136, height(i)), "#486674")
for i in range(0, 241, 60):
    d.line((541 + i, 50), (541 + i, 450), "#c7d5d7", 0.7)
    d.text(541 + i, 468, str(i), 11)
top = 0
for bottom, name, color, sizes in layers:
    patch = d.rect(136, height(bottom), 210, (bottom - top) * 2.5, color, "#735e50")
    d.grains(patch, 450, ["#694e36", "#fff4d8", "#945a38"], size=sizes, alpha=0.56)
    d.line((346, height(bottom)), (790, height(bottom)), "#799099", 0.9, linestyle="--")
    d.text(426, height((bottom + top) / 2), name, 13)
    top = bottom
points = [(541 + value, height(i * 10)) for i, value in enumerate(diameter)]
for a, b in zip(points, points[1:]):
    d.line(a, b, "#1b6970", 2)
for x, y in points:
    d.oval(x, y, 10, 10, "white", "#1b6970", 1.6)
d.text(784, 19, "模拟钻孔  ZK01", 10, ha="right")

for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / f"{Path(__file__).stem}.{fmt}", dpi=280, transparent=False)
