"""合成数字时序：时钟、使能、总线、未知/高阻状态。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from plotforge import Drawing
d=Drawing(1030,500)
d.text(38,461,"Digital acquisition timing",20,ha="left",fontweight="bold")
d.text(38,428,"Intervals, not interpolated observations",13,"#69858b",ha="left")
d.timing({"CLK":[0,1,0,1,0,1,0,1],"ENABLE":[0,0,1,1,1,1,0,0],
          "BUS":["Z","Z","0x2A","0x2A","0x9C","0x9C","X","Z"],
          "VALID":[0,0,0,1,0,1,0,0]},
         times=[0,1,2,3,4,5,6,7,8],origin=(175,106),width=785,row_gap=85,amplitude=38,x_label="Time (arbitrary unit)",edges=[3,5],font_size=13)
d.text(38,30,"X  =  unknown     Z  =  high impedance",12,"#69858b",ha="left")
for fmt in ("png","svg"):
    d.save(here.parent/"images"/f"{Path(__file__).stem}.{fmt}",dpi=240)
