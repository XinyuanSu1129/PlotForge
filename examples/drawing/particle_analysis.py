"""颗粒分割与等效圆直径。用同一组模拟椭圆演示从图像到粒径分布的计算。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import numpy as np
from plotforge import Drawing

d = Drawing(1040, 410, seed=28)
rng = np.random.default_rng(28)
# 每个格位生成一颗不相交的椭圆，长短轴以逻辑单位计。
particles = [
    (25 + 48 * i, 25 + 48 * j, rng.uniform(14, 40), rng.uniform(10, 28)) for i in range(6) for j in range(6)
]
microns = 2.0
diameters = [np.sqrt(w * h) * microns for _, _, w, h in particles]
bins = np.arange(20, 81, 10)
counts, _ = np.histogram(diameters, bins)
colors = ["#415582", "#28778c", "#279b91", "#a6b966", "#dda047", "#c75d39"]
for i, title in enumerate(["A    模拟颗粒", "B    粒径分级", "C    等效圆直径"]):
    d.text(30 + 343 * i, 378, title, 16, ha="left", fontweight="bold")
for panel in (0, 1):
    with d.group(f"颗粒 {panel}", origin=(30 + 343 * panel, 65)):
        d.rect(0, 0, 290, 290, "#203746" if panel == 0 else "#eff3f3")
        for (x, y, w, h), diameter in zip(particles, diameters):
            color = colors[np.searchsorted(bins, diameter, side="right") - 1]
            patch = d.oval(x, y, w, h, color if panel else "#d4c3aa")
            if not panel:
                d.grains(patch, 38, ["#8c7158", "#fff3d9"], size=(0.5, 2))
d.line((33, 33), (33 + 100 / microns, 33), "#193946", 3)
d.text(97, 33, "100 μm", 12, ha="left")
d.text(517, 33, f"颗粒数   n = {len(particles)}", 13)
with d.group("直方图", origin=(717, 65)):
    for i, (count, color) in enumerate(zip(counts, colors)):
        h = count * 245 / max(counts)
        d.rect(i * 47, 0, 45, h, color)
        d.text(i * 47 + 22, h + 15, str(count), 12)
    d.line((0, 0), (282, 0))
    for i, value in enumerate(bins):
        d.text(i * 47, -17, str(value), 11)
    d.text(141, -45, "直径（μm）", 12)

for fmt in ("svg", "pdf", "png"):
    d.save(here.parent / "images" / f"{Path(__file__).stem}.{fmt}", dpi=280, transparent=False)
