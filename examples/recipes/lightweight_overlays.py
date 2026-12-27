"""轻量叠图：曲线、散点、区间带、柱形插图与关键点标注。"""
from pathlib import Path
import sys
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib
matplotlib.use("Agg")
import numpy as np
import plotforge as pf

# 合成示例数据；无实测含义。不同曲线可以使用不同长度的采样。
x = np.linspace(0, 10, 101)
y = 1.2 + 2.4 * (1-np.exp(-x/3.6))
cfg = pf.settings(preset="journal_inward", canvas={"size":(8,5), "gradient":("#e5edf0","#f9faf7")},
                  x={"label":"Time (h)", "limits":(0,10)}, y={"label":"Response (a.u.)", "limits":(0,4.5)})
layers = [
    dict(kind="band", x=x, lower=y-.18, upper=y+.18, fill_color="#8db1b6", alpha=.38, zorder=1),
    dict(kind="line", x=[0,2,4,6,8,10], y=[.9,1.4,1.85,2.2,2.52,2.62],
         line_style="--", line_color="#b87d65", line_width=1.8, label="Reference"),
    dict(kind="scatter", x=[1,3,5,7,9], y=[1.8,2.53,2.91,3.28,3.45],
         point_color="#386f78", edge_color="white", point_area=42, line_width=.9, label="Samples"),
    dict(kind="inset", bounds=[.63,.11,.30,.31], title="Summary", overlays=[
        dict(kind="bar", x=[1,2,3], y=[1.3,2.6,3.4], fill_color="#9bb9b5", edge_color="#567b7d",bar_width=.55)
    ]),
]
assert pf.validate("line",x,y,config=cfg,overlays=layers)
r=pf.plot("line",x,y,config=cfg, line_color="#386f78",line_width=2.4,overlays=layers)
r.add("arrow",start=(4.7,3.87),end=(3.1,2.62),line_color="#4f6269",line_width=1.2)
r.add("text",position=(5.1,4.05),text="Response rise",font_size=12,ha="left")
r.add("circle",center=(3,2.53),radius=9,mode="points",line_width=1.4,line_color="#b87d65",name="highlight")
r.add("hline",y=1.2,span=(0,.16),line_style=":",line_color="#657379")
r.axes[0].lines[0].set_label("Signal")
r.set_legend(loc="lower left",frameon=False)
print(r.save(here.parent/"images"/(Path(__file__).stem+".png"),dpi=240))
