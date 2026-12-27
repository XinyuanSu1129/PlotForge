"""岩盐型理想结构示意：显式晶胞基矢、分数坐标与球面半径，非实测结构参数。"""
import sys
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/"recipes"))
from regression_fit import pf,journal,export
cell=np.eye(3)
fractional=[[0,0,0],[0,.5,.5],[.5,0,.5],[.5,.5,0],
            [.5,0,0],[0,.5,0],[0,0,.5],[.5,.5,.5]]
species=["Na"]*4+["Cl"]*4
cfg=pf.settings(preset=journal("理想岩盐型晶胞  ·  分数坐标与示意半径"), canvas=dict(
    palette=("#c58b50","#528b84")),frame=dict(grid=False))
r=pf.plot("crystal_cell",cell,fractional,species,radii={"Na":.095,"Cl":.155},
          elevation=22,azimuth=-57,config=cfg)
export(r,__file__)
