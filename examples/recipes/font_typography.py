"""科研中英混排：宋体与 Times New Roman，真实化学式上下标。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
import matplotlib
matplotlib.use("Agg")
import numpy as np
import plotforge as pf

# Synthetic curves demonstrate typography, not measured pigment aging data.
x=np.linspace(0,10,120)
cfg=pf.settings(preset="journal_inward",title="颜料变化示意 / Pigment response",
    canvas={"size":(8,4.8),"gradient":("#e5ecef","#f9faf6")},
    x={"label":"时间 Time (h)","limits":(0,10)},y={"label":"归一化信号 Signal","limits":(0,1.1)})
r=pf.plot("line",x,np.exp(-x/5),config=cfg,line_color="#b47762",line_width=2.5)
r.axes[0].lines[0].set_label("铅丹 Pb₃O₄")
r.add("line",x=x,y=1-np.exp(-x/5),line_color="#527f86",line_width=2.5,label="二氧化铅 PbO₂")
r.add("text",position=(5.5,.52),text="混排：Cu²⁺ / As(V) / Fe₂O₃",font_size=12,ha="left")
r.add("text",position=(5.5,.39),text="Math: $y=e^{-t/5}$",font_size=12,ha="left")
r.set_legend(loc="upper right")
print(r.save(here.parent/"images"/(Path(__file__).stem+".png"),dpi=240))
