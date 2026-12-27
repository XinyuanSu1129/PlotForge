"""回归影响诊断图 · 杠杆值与 Cook 距离。合成演示数据，仅说明绘图接口。"""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
import matplotlib
matplotlib.use("Agg")
import numpy as np
import plotforge as pf

cfg=pf.settings(preset="journal_inward",canvas={"gradient":None,"palette":("#397a8c","#b66c5b","#7b9164","#8b789a")},
                font={"title":16,"label":13,"tick":11,"legend":10,"weight":"normal"},
                frame={"grid":False},export={"dpi":240})
rng=np.random.default_rng(9)
# 预设的诊断量用于展示图型；没有执行真实回归。
leverage=np.r_[rng.beta(2,9,42)*.4,.32,.41,.28]
residuals=np.r_[rng.normal(0,.9,42),2.7,-3.2,2.1]
cooks_distance=np.r_[rng.uniform(0,.025,42),.21,.65,.14]
labels=[f"S{i+1:02d}" for i in range(len(leverage))]
result=pf.plot("influence",leverage,residuals,cooks_distance,labels=labels,
               leverage_threshold=.18,config=cfg)

print(result.save(here/"images"/("plot_influence.png")))
