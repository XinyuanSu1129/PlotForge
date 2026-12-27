"""半径与直径标注。几何圆为示意，不是粒度实测。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from plotforge import Drawing
d=Drawing(840,400)
d.text(44,365,"Circular dimensions",20,ha="left",fontweight="bold")
# Both illustrative circles share a display scale; the dimension calls specify µm.
for center,color,r in [((230,168),"#dbece8",108),((610,168),"#eee2d4",85)]:
    d.oval(*center,r*2,r*2,color,"#668a8a",1.3)
    d.line((center[0]-r-12,center[1]),(center[0]+r+12,center[1]),"#a2afad",.65,linestyle=":")
    d.line((center[0],center[1]-r-12),(center[0],center[1]+r+12),"#a2afad",.65,linestyle=":")
    d.oval(*center,5,5,"#284455")
d.radial_dimension((230,168),108,kind="radius",angle=39,units_per_value=3,unit="µm",font_size=15)
d.radial_dimension((610,168),85,kind="diameter",angle=35,units_per_value=3,unit="µm",font_size=15)
d.text(230,30,"Radius",14,fontweight="bold")
d.text(610,30,"Diameter",14,fontweight="bold")
for fmt in ("png","svg"):
    d.save(here.parent/"images"/f"{Path(__file__).stem}.{fmt}",dpi=260)
