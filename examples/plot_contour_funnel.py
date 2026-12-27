"""显著性分区漏斗图 · 效应与精度。合成演示数据，仅说明绘图接口。"""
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
rng=np.random.default_rng(2)
se=rng.uniform(.045,.32,49)
effect=.12+rng.normal(0,se)
result=pf.plot("contour_funnel",effect,se,null_effect=0.,reference=.12,config=cfg)

print(result.save(here/"images"/("plot_contour_funnel.png")))
