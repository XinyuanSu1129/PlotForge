"""逐边线型与颜色：圆形网络的可靠性分级。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
import matplotlib
matplotlib.use("Agg")
import numpy as np
import plotforge as pf

# 任意模拟关系，非相关系数、非科学证据。权重与线型含义分离。
labels=["A","B","C","D","E","F"]
a=np.zeros((6,6))
pairs=[(0,2),(0,4),(1,3),(1,5),(2,4),(3,5),(4,5)]
for i,j in pairs:
    a[i,j]=a[j,i]=1
styles=[dict(source=i,target=j,line_style="--" if k in (1,3,5) else "-",
             line_color="#b68166" if k in (1,3,5) else "#538f94",line_width=2.3,alpha=.9)
        for k,(i,j) in enumerate(pairs)]
r=pf.plot("network",a,labels=labels,groups=[0,0,1,1,2,2],circular=True,edge_styles=styles,
          config=pf.settings(canvas={"size":(7,6)}))
r.add("segment",start=(.04,.05),end=(.13,.05),coordinates="axes",line_color="#538f94",line_width=2.5)
r.add("text",position=(.15,.05),text="Class I",coordinates="axes",ha="left",font_size=11)
r.add("segment",start=(.58,.05),end=(.67,.05),coordinates="axes",line_color="#b68166",line_width=2.5,line_style="--")
r.add("text",position=(.69,.05),text="Class II",coordinates="axes",ha="left",font_size=11)
print(r.save(here.parent/"images"/(Path(__file__).stem+".png"),dpi=240))
