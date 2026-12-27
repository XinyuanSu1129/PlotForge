"""阻抗谱 Nyquist 示例：合成 RC 响应和理想参考曲线，明确 -Im(Z) 轴。"""
import sys
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/"recipes"))
from regression_fit import pf,journal,export
rng=np.random.default_rng(785)
def response(f):
    return 45+400/(1+2j*np.pi*f*400*2.6e-5)
frequency=np.geomspace(100000,.5,25)
fit=response(np.geomspace(1e6,.05,400))
z=response(frequency)+rng.normal(0,2.5,len(frequency))+1j*rng.normal(0,2.5,len(frequency))
r=pf.plot("nyquist",z,frequency=frequency,fit=fit,label_indices=[13,17,21],
          unit="Ω",point_area=68,line_width=1.8,config=journal("阻抗谱：合成响应及理论参考"))
export(r,__file__)
