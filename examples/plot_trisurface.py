"""不规则采样三角曲面。高度场为模拟函数，不是壁画真实表面。"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import plotforge as pf

from matplotlib.tri import Triangulation
rng=np.random.default_rng(24)
x=rng.uniform(-3,3,130)
y=rng.uniform(-2.3,2.3,130)
z=.75*np.exp(-((x-.75)**2+(y-.4)**2)/1.2)-.42*np.exp(-((x+1.2)**2+(y+.4)**2)/1.4)+.08*x
tri=Triangulation(x,y).triangles
# 模拟一块未观测区域；剔除与该区相交的三角形（这里以顶点判据示意）。
mask=np.any((x[tri] < -1.2) & (y[tri] > .7),axis=1)
result=pf.plot(
    "trisurface",x,y,z,triangles=tri,mask=mask,cmap="cividis",
    line_width=.3,edge_color="#f5f5ee95",z_label="高度 (mm)",colorbar_label="模拟高度 (mm)",
    config=pf.settings(preset="journal_inward",title="不规则采样三角网曲面 / 模拟数据",
                       canvas={"size":(8.1,6.2)},x={"label":"x (cm)"},y={"label":"y (cm)"},
                       export={"dpi":300}),
)

print(result.check_quality()["issues"])
print(result.save(here / "images" / (Path(__file__).stem + ".png")))
