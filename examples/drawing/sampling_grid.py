"""考古探方与分层采样布点。模拟平面图，坐标单位为米。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge import Drawing

d = Drawing(890, 488, seed=12)
# 探方西南角为 (0, 0)。一个网格代表 1 m，标尺使用相同倍率。
unit = 68
samples = [(0.6, 0.8), (2.2, 2.1), (3.4, 4.3), (5.8, 3.9), (6.3, 1.8), (6.3, 0.7)]
with d.group("探方", origin=(73, 61)):
    base = d.rect(0, 0, 8 * unit, 5 * unit, "#f5eddd", "#8e7758")
    d.grains(base, 1800, ["#ccae87", "#b88f63"], size=(0.3, 1.6), alpha=0.5)
    pit = d.poly(
        [(46, 129), (109, 212), (179, 216), (217, 174), (195, 106), (142, 58), (62, 82)],
        "#dcc199",
        "#906c49",
        1.3,
    )
    d.grains(pit, 300, ["#ae8258", "#f8ecd6"], size=(1, 4))
    for i in range(8):
        d.rect(259 + 32 * i, 294 - 25 * i, 30, 24, "#92b6b1", "#366a6c", r=4)
    for i in range(9):
        d.line((unit * i, 0), (unit * i, 340), "#665f56", 0.7, linestyle=":", alpha=0.65)
        d.text(unit * i, -21, str(i), 11)
    for j in range(6):
        d.line((0, unit * j), (544, unit * j), "#665f56", 0.7, linestyle=":", alpha=0.65)
        d.text(-22, unit * j, str(j), 11)
    for i, (x, y) in enumerate(samples, 1):
        d.oval(x * unit, y * unit, 16, 16, "#b33724", "#ffffff", 1.6)
        d.text(
            x * unit + (-47 if i in (3, 5) else 13),
            y * unit + 13,
            f"S{i:02}",
            11,
            ha="left",
            fontweight="bold",
        )

d.text(73, 449, "T01    探方平面与采样点", 19, ha="left", fontweight="bold")
d.text(613, 448, "模拟数据   /   m", 12, ha="right")
d.text(754, 431, "N", 15)
d.arrow((754, 328), (754, 410), "#193946", 2, size=22)
for i, (color, name) in enumerate([("#b33724", "采样点"), ("#92b6b1", "石列"), ("#dcc199", "灰坑")]):
    y = 262 - i * 46
    if i == 0:
        d.oval(690, y, 15, 15, color)
    else:
        d.rect(678, y - 9, 24, 18, color)
    d.text(722, y, name, 14, ha="left")
d.rect(686, 79, unit, 9, "#193946")
d.rect(754, 79, unit, 9, "white", "#193946")
d.text(754, 110, "2 m", 13)

for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / f"{Path(__file__).stem}.{fmt}", dpi=280, transparent=False)
