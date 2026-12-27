"""风羽场。演示数据为有旋流的局地方形区域，不是气象实测。"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import plotforge as pf

x,y=np.meshgrid(np.linspace(-2, 2, 9), np.linspace(-1.6, 1.6, 8))
positions=np.stack([x,y],axis=-1)
u=5.7-2.8*y+2*np.exp(-(x*x+y*y))
v=3.2*x
u[1,3]=np.nan  # 缺测风向量留空
result = pf.plot(
    "wind_barbs", positions, u, v, speed_unit="m/s", barb_length=8.5,
    cmap="plasma", colorbar_label="模拟风速 (m/s)", line_width=.85,
    config=pf.settings(preset="journal_inward", title="局地风羽矢量场 / 模拟数据",
                       canvas={"size": (8.2, 5.4)}, x={"label": "东向距离 (km)"},
                       y={"label": "北向距离 (km)"}, export={"dpi": 300}),
)

print(result.check_quality()["issues"])
print(result.save(here / "images" / (Path(__file__).stem + ".png")))
