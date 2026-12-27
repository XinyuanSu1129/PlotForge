"""自相关函数图 · 时间序列诊断。合成演示数据，仅说明绘图接口。"""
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
rng = np.random.default_rng(43)
values = np.zeros(250)
noise = rng.normal(size=len(values))
for i in range(1,len(values)):
    values[i] = .77*values[i-1]+noise[i]
result=pf.plot("acf",values,max_lags=30,config=cfg)

print(result.save(here/"images"/("plot_acf.png")))
