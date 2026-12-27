"""AND、NOT、OR 组合信号示意。门的输入端口按从上到下编号。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from plotforge import Drawing
d=Drawing(990,420)
d.text(38,385,"Logic gate interconnection",20,ha="left",fontweight="bold")
d.text(38,355,"Boolean function: Y = (A AND B) OR (NOT C)",14,"#69858b",ha="left")
d.logic_gate("and1",(315,250),"and",inputs=2,label="AND",width=155,height=76)
d.logic_gate("not1",(315,104),"not",inputs=1,label="NOT",width=155,height=68)
d.logic_gate("or1",(675,176),"or",inputs=2,label="OR",width=155,height=84)
for label,port in [("A","and1.in1"),("B","and1.in2"),("C","not1.in1")]:
    x,y=d.anchor_point(port)
    d.text(100,y,label,15,ha="right")
    d.connect((112,y),port,arrow=False,line_color="#284455",line_width=1.5)
for a,b in [("and1.out","or1.in1"),("not1.out","or1.in2")]:
    d.connect(a,b,route="orthogonal",arrow=False,line_color="#284455",line_width=1.5)
d.connect("or1.out",(875,176),arrow=False,line_color="#284455",line_width=1.5)
d.text(895,176,"Y",15,ha="left")
for fmt in ("png","svg"):
    d.save(here.parent/"images"/f"{Path(__file__).stem}.{fmt}",dpi=260)
