"""下半球等面积极点密度，演示模拟构造面产状的双峰方向。"""
import sys
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/"recipes"))
from regression_fit import pf,journal,export

rng=np.random.default_rng(541)
strike=np.concatenate([rng.normal(42,14,80),rng.normal(292,18,55)])%360
dip=np.clip(np.concatenate([rng.normal(48,10,80),rng.normal(66,8,55)]),0,90)
r=pf.plot("stereonet",strike,dip,projection="equal_area",bandwidth=12,levels=12,
          cmap="YlGnBu",point_area=18,config=journal("构造面极点密度  ·  等面积下半球"))
export(r,__file__)
