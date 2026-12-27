"""薄凸透镜两条近轴主光线，给定参数精确按薄透镜公式求像。无实测。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from plotforge import Drawing
d=Drawing(920,460)
d.text(40,425,"薄凸透镜近轴成像示意",20,ha="left",fontweight="bold")
d.text(40,393,"1/f = 1/u + 1/v",16,"#69858b",ha="left")
r=d.thin_lens((435,205),focal_length=108,object_distance=230,object_height=54,aperture=158,axis_span=(-320,348),font_size=14)
# The lens component already annotates the image distance v.
d.text(435+r["image_distance"],112,f"m = {r['magnification']:.2f}",14)
for fmt in ("png","svg"):
    d.save(here.parent/"images"/f"{Path(__file__).stem}.{fmt}",dpi=260)
