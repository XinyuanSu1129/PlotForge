"""Kaplan–Meier 生存曲线 · 右删失。合成演示数据，仅说明绘图接口。"""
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
rng = np.random.default_rng(23)
event_time=rng.exponential(40,100)
censor_time=rng.uniform(25,100,100)
durations=np.minimum(event_time,censor_time)
events=(event_time<=censor_time).astype(int)
result=pf.plot("kaplan_meier", durations,events,config=cfg)

print(result.save(here/"images"/("plot_kaplan_meier.png")))
