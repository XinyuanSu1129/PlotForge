"""自动DAG分层与节点分组。假想证据处理流程；箭头不代表考古推断。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from plotforge import Drawing
d=Drawing(1140,460)
d.text(45,427,"Evidence processing DAG",19,ha="left",fontweight="bold")
# The API uses the longest dependency path and rejects cycles.
d.dag({"raw":"Raw spectra","im":"Raw images","cal":"Calibration","correct":"Rectification","join":"Registration","review":"Independent\nvalidation"},
      [("raw","cal"),("im","correct"),("cal","join"),("correct","join"),("join","review")],
      origin=(145,124),node_width=176,node_height=68,layer_gap=275,node_gap=148,
      groups={"Input":["raw","im"],"Pre-processing":["cal","correct"],"Integration":["join"],"Review":["review"]},font_size=13)
# Named anchors remain accessible after automatic layout.
for fmt in ("png","svg"):
    d.save(here.parent/"images"/f"{Path(__file__).stem}.{fmt}",dpi=220)
