"""外部网格可视化：基底上的模拟八边形晶体，不作 Wulff 平衡形貌计算。"""
import sys
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/"recipes"))
from regression_fit import pf,journal,export
a=np.pi/8+np.arange(8)*np.pi/4
v=np.vstack([np.c_[r*np.cos(a),r*np.sin(a),np.full(8,z)] for r,z in [(1.05,0),(1.2,.36),(.62,1.5)]])
faces=[[7,6,5,4,3,2,1,0],list(range(16,24))]
for k in range(2):
    for i in range(8):
        j=(i+1)%8
        faces.append([k*8+i,k*8+j,(k+1)*8+j,(k+1)*8+i])
colors=["#a2b1ad","#7eaea5"]+["#b6ccd2","#86a8bb"]*4+["#66a297","#97c0b9"]*4
cfg=pf.settings(preset=journal("基底晶体形貌  ·  外部面片渲染"),frame=dict(grid=False))
r=pf.plot("crystal_morphology",v,faces,substrate_z=0,face_colors=colors,elevation=27,azimuth=-45,config=cfg)
export(r,__file__)
