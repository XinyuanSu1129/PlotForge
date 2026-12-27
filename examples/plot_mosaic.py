"""列联表马赛克图 · 边际与条件比例。合成演示数据，仅说明绘图接口。"""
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
values=np.array([[28,12,8],[12,28,20],[15,8,24]])
result=pf.plot("mosaic",values,row_labels=["North","Central","South"],
               column_labels=["Group I","Group II","Group III"],config=cfg)

print(result.save(here/"images"/("plot_mosaic.png")))
