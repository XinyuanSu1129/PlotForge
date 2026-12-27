"""同一单位下，矿源参照和模拟样品的元素相对浓度曲线。"""
import sys
from pathlib import Path
import numpy as np
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

elements = ["La","Ce","Pr","Nd","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu"]
reference = np.array([22,43,5,19,4.1,.8,3.6,.55,3.3,.6,1.8,.24,1.6,.23])
ratio = np.array([[4.5,4.1,3.6,2.9,1.9,.8,1.8,1.4,1.3,1.1,1,.9,.8,.9],
                  [.65,.67,.7,.8,1.05,.32,1.1,1.3,1.6,1.8,2,2.1,2.4,2.5],
                  [1.1,1.4,1.3,1.2,1.2,1.15,1,1.1,1.15,1.17,1.1,1.14,1.16,1.2]])
values=ratio*reference
mask=np.zeros_like(values,dtype=bool); mask[1,8]=True
cfg=journal("稀土元素标准化分布", "元素", "模拟样本 / 模拟参考组成")
r=pf.plot("geochemical_spider",elements,values,reference,
          labels=["类型 A","类型 B","类型 C"],below_detection=mask,
          reference_label="模拟参考组成",config=cfg,line_width=1.8)
export(r,__file__)
