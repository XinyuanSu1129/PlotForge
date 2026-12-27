"""概率校准曲线 · 模型可靠性。合成演示数据，仅说明绘图接口。"""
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
rng = np.random.default_rng(41)
probability = rng.uniform(.04,.96,1200)
truth = rng.binomial(1, probability)
scores = probability**1.7/(probability**1.7 + (1-probability)**1.7)
result = pf.plot("calibration",truth,scores,bins=10,strategy="uniform",config=cfg)

print(result.save(here/"images"/("plot_calibration.png")))
