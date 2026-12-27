"""RC低通测量概念电路：符号及命名端口，非电路仿真。"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from plotforge import Drawing
d=Drawing(920,510)
d.text(38,475,"RC low-pass circuit",20,ha="left",fontweight="bold")
# Reusable symbols share named ports for exact connections.
d.circuit("source",(155,215),"source",width=115,height=78,angle=90)
d.text(85,215,"Vin",14)
d.circuit("R",(435,340),"resistor",width=150,height=64,label="R",font_size=15)
d.circuit("C",(675,215),"capacitor",width=130,height=70,angle=-90)
d.text(745,215,"C",15)
d.circuit("output",(675,340),"junction",width=45,height=45)
d.circuit("base",(675,90),"junction",width=45,height=45)
d.circuit("ground",(675,50),"ground",width=75,height=58)
for a,b in [
 ("source.out",(155,340)),((155,340),"R.in"),("R.out","output.center"),
 ("output.center","C.in"),("C.out","base.center"),("source.in",(155,90)),((155,90),"base.center"),
 ("base.center","ground.in"),("output.center",(825,340))]:
    d.connect(a,b,arrow=False,line_color="#284455",line_width=1.5)
d.oval(825,340,11,11,"white","#284455",1.4);d.text(825,370,"Vout",15)
for fmt in ("png","svg"):
    d.save(here.parent/"images"/f"{Path(__file__).stem}.{fmt}",dpi=260)
