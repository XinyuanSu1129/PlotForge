"""热图叠加局部图片、轮廓、文字与任意曲线。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
import matplotlib
matplotlib.use("Agg")
import numpy as np
import plotforge as pf
from plotforge.annotations import Circle, Curve
from matplotlib.path import Path as MplPath

# 合成标量场与局部区域，仅演示空间叠加，不是材料实测。
x=np.linspace(-3,3,65); y=np.linspace(-2,2,49); xx,yy=np.meshgrid(x,y)
z=np.exp(-((xx-.8)**2+(yy-.5)**2)*1.2)+.7*np.exp(-((xx+1.2)**2+(yy+.6)**2))
r=pf.plot("contour",x,y,z,config=pf.settings(preset="journal_inward",canvas={"size":(8,5)},
              x={"label":"x (mm)"},y={"label":"y (mm)"}))
rgba=matplotlib.colormaps["viridis"](z[24:45,35:58])
r.add("image",source=rgba,bounds=(.06,.65,.24,.28),coordinates="axes")
r.add("rectangle",origin=(.06,.65),width=.24,height=.28,coordinates="axes",
      edge_color="#f5f5e9",line_width=1.4)
r.add("text",position=(.18,.60),coordinates="axes",text="Detail",font_size=11,color="#f5f5e9")
r.add("polygon",vertices=[(-.05,.15),(1.5,.15),(1.5,1.1),(-.05,1.1)],
      edge_color="#282e37",line_style="--",line_width=1.5)
r.add(Curve(vertices=[(-1.2,-.6),(-.5,-.1),(-.2,1.2),(.8,.5)],codes=[MplPath.MOVETO,MplPath.CURVE4,MplPath.CURVE4,MplPath.CURVE4],
            color="#fdf8e9",linewidth=1.8,linestyle=":"),
      Circle(center=(-1.2,-.6),radius=6,mode="points",color="#fdf8e9",linewidth=1.5))
print(r.save(here.parent/"images"/(Path(__file__).stem+".png"),dpi=240))
