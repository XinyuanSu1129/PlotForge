"""泰勒图 · 多模型预测评价。合成演示数据，仅说明绘图接口。"""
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
rng = np.random.default_rng(42)
time = np.linspace(0, 3*np.pi, 110)
observed = np.sin(time) + rng.normal(0,.08,110)
predicted = np.array([.95*np.sin(time+.18)+rng.normal(0,.22,110),
                      1.22*np.sin(time+.45)+rng.normal(0,.14,110),
                      .8*np.sin(time+.60)+rng.normal(0,.32,110)])
result = pf.plot("taylor", observed, predicted, labels=["Model A","Model B","Model C"],
                 normalize=True, config=cfg)

print(result.save(here/"images"/("plot_taylor.png")))
