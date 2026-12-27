"""遗址分区采样的欧氏 Voronoi 图。所有坐标和色差均为模拟数据。"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import plotforge as pf

# 采样坐标以厘米表示；每个胞元的颜色取所属采样点的数值，不做插值。
rng = np.random.default_rng(36)
points = np.column_stack([rng.uniform(8, 92, 22), rng.uniform(5, 55, 22)])
values = 8 + 4 * np.exp(-((points[:, 0] - 68) ** 2 + (points[:, 1] - 32) ** 2) / 610)
values += rng.normal(0, .6, len(points))
boundary = [(0, 0), (100, 0), (100, 60), (9, 60), (0, 49)]
result = pf.plot(
    "voronoi", points, boundary=boundary, values=values,
    cmap="YlGnBu", point_area=35, line_width=1.0, edge_color="#53717b", colorbar_label="模拟色差 ΔE",
    config=pf.settings(preset="journal_inward", title="壁面采样的最近点覆盖区 / 模拟数据",
                       canvas={"size": (8, 5)}, x={"label": "水平位置 (cm)"},
                       y={"label": "竖直位置 (cm)"}, export={"dpi": 300}),
)
assert np.isclose(result.statistics["areas"].sum(), 100*60 - 9*11/2)

print(result.check_quality()["issues"])
print(result.save(here / "images" / (Path(__file__).stem + ".png")))
