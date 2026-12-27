"""命名锚点与随动连接：移动节点后连接自动更新。示意科研流程。"""
from pathlib import Path
import sys
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from plotforge import Drawing

d=Drawing(960,335)
d.text(40,305,"Live named anchors",20,ha="left",fontweight="bold")
d.text(40,275,"Move a node, preserve the connections",13,"#69858b",ha="left")
for name,x,y,label in [("sample",155,155,"Sample"),("acquire",455,155,"Acquire"),("archive",805,155,"Archive")]:
    d.anchored_node(name,(x,y),label,width=190,height=80,ports={"signal":(95,20)})
for start,end in [("sample.east","acquire.west"),("acquire.east","archive.west")]:
    d.connect(start,end,line_width=1.6,arrow_size=17)
d.transform_group("acquire",dy=30)
for name in ("sample","acquire","archive"):
    for place in ("east","west"):
        x,y=d.anchor_point(f"{name}.{place}")
        d.oval(x,y,7,7,"#327e80")
# The named anchor coordinates are recomputed after the group transform.
for fmt in ("png","svg"):
    d.save(here.parent/"images"/f"{Path(__file__).stem}.{fmt}",dpi=260)
