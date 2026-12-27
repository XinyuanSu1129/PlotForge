"""单样本 SHAP 贡献瀑布图。合成演示数据，仅说明绘图接口。"""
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
# 合成的 SHAP 加性贡献值；仅演示已有 SHAP 值可视化。
labels=["Humidity","Temperature","Exposure","Binder","Particle size","Salt content"]
contributions=[.64,-.31,.26,-.12,.09,-.08]
result=pf.plot("shap_waterfall",0.2,contributions,labels,output_label="Illustrative model output",
               config=cfg)

print(result.save(here/"images"/("plot_shap_waterfall.png")))
