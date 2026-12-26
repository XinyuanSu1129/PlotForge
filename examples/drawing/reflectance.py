"""反射光谱采集光路与测量角。示意入射方向和法向接收，无实测光谱。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import numpy as np
from plotforge import Drawing

d = Drawing(900, 480, seed=18)
ink, light, received = "#194356", "#cc6326", "#148880"
base = d.rect(173, 60, 544, 64, "#dfc9a9", "#826746", r=3)
d.grains(base, 760, ["#957455", "#ffebca"], size=(0.6, 3.2))
d.rect(173, 124, 544, 14, "#9c4633")
d.text(445, 30, "样品截面", 14)
d.line((716, 131), (757, 131), ink)
d.text(768, 131, "颜料层", 13, ha="left")
# 光斑中心为局部原点，角度相对于表面法线。
with d.group("测量平面", origin=(445, 138)):
    d.poly([(-204, 172), (-172, 204), (19, 0), (-19, 0)], "#f7d78f", alpha=0.65)
    d.arrow((-185, 185), (0, 0), light, 2.2, size=18)
    d.poly([(-15, 0), (-28, 194), (28, 194), (15, 0)], "#c5eae4")
    d.arrow((0, 0), (0, 193), received, 2.2, size=18)
    for x, y in [(105, 168), (166, 123), (204, 65)]:
        d.arrow((0, 0), (x, y), "#728d9b", 1.3, linestyle="--", size=12)
    angle = np.linspace(0, np.pi / 4, 24)
    arc = list(zip(-85 * np.sin(angle), 85 * np.cos(angle)))
    for a, b in zip(arc, arc[1:]):
        d.line(a, b, ink, 1)
    d.text(-48, 107, "45°", 15)
    d.oval(0, 0, 45, 9, "#ffcf67", light)
with d.group("光源", origin=(257, 326), angle=45):
    d.rect(-36, 0, 72, 103, ink, r=8)
    d.rect(-31, -8, 62, 15, "#ffc16a", ink)
    for y in range(50, 90, 10):
        d.line((-24, y), (24, y), "#86a6b0", 2)
d.text(99, 345, "入射光源", 14)
d.rect(407, 332, 76, 91, ink, r=6)
d.rect(414, 328, 62, 10, "#75d5c9", ink)
d.line((483, 383), (643, 383), received, 2.4)
d.rect(643, 348, 172, 70, "#e0f3ef", received, 1.3, r=10)
d.text(729, 383, "光谱仪", 15)
d.text(445, 451, "法向探头  0°", 14)
d.text(561, 405, "光纤", 12)
d.text(709, 258, "漫反射", 14)

for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / f"{Path(__file__).stem}.{fmt}", dpi=280, transparent=False)
