"""TAS 风格通用分区图。分区和数据均为示意，不能用于真实岩石命名。"""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/"recipes"))
from regression_fit import pf,journal,export
regions={
    "示意区 A":[[40,0],[55,0],[55,4],[48,5],[40,4]],
    "示意区 B":[[48,5],[55,4],[61,5.5],[61,10],[50,9]],
    "示意区 C":[[55,0],[72,0],[72,7],[61,5.5],[55,4]],
    "示意区 D":[[61,5.5],[72,7],[72,12],[61,10]]
}
x=[44,47,49,52,54,55.5,58,60,61,63,64,66,67,69,70]
y=[2.3,3.1,2.7,3.2,5.8,6.6,6.8,7.9,4.5,3.8,4.4,5.1,9.7,10.5,8.8]
groups=["组Ⅰ"]*5+["组Ⅱ"]*5+["组Ⅲ"]*5
cfg=pf.settings(preset=journal("TAS 风格分区模板（非正式分类）",r"SiO$_2$ (%)",r"Na$_2$O+K$_2$O (%)"),frame=dict(grid=False))
r=pf.plot("classification",x,y,regions,"模拟分区，非 IUGS 岩石分类",
          groups=groups,point_area=64,config=cfg)
export(r,__file__)
