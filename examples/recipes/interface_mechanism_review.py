"""多层材料界面、胶结网络与湿润迁移机制插画及高清审阅。图为概念示意，不代表实测。"""

from pathlib import Path
import argparse
import sys

import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))

import plotforge as pf
from plotforge.drawing.mechanism import shaded_sphere, filament, curved_flow
from plotforge.review import review_image


def draw():
    d=pf.Drawing(1200,690,seed=28)
    ink="#233f4c"; grey="#667e83"; teal="#347d88"; blue="#629fc4"
    rose="#b98086"; ochre="#b98d6a"; oxide="#ab5f44"
    d.text(48,652,"多层壁画界面与湿润条件下的组分迁移",24,ink,ha="left",fontweight="bold")
    d.text(48,620,"概念性机制示意   ·   颗粒、胶结介质与水膜分层表达",12,grey,ha="left")
    d.line((48,601),(1152,601),"#c9dcdd",.85)

    # Main cross-section: a single finite material block. The two sides show
    # conceptual dry/wet regimes, not two measured objects.
    # Native vector paths, no bitmap text or fabricated micrograph.
    d.text(244,565,"较干燥界面",15,ink,fontweight="bold")
    d.text(547,565,"润湿界面（假设）",15,teal,fontweight="bold")
    d.rect(54,520,370,31,"#f7efdf",r=12)
    d.rect(424,520,310,31,"#e5f3f3",r=12)
    d.text(71,535,"环境改变前",11,ochre,ha="left")
    d.text(443,535,"水分进入 · 可能形成连通液相",11,teal,ha="left")

    # Soft cross section with small aggregate texture, irregular interfaces.
    # Main panel dimensions: x=60..730 and y=140..440.
    d.shadow(392,141,644,31,.10)
    def layer(base, top, color, edge, n, grain_colors):
        x0,x1=60,730
        # shared wavy interface geometry; four cubic segments close the contour.
        p=d.path([(x0,base),(x1,base),(x1,top),
          (685,top+7),(637,top-6),(560,top+1),
          (489,top+7),(454,top-5),(383,top),
          (310,top+4),(242,top-8),(170,top+1),
          (111,top+7),(80,top-4),(x0,top),
          (x0,base)],
          [1,2,2]+[4]*12+[2],fill=color,edge=edge,lw=.55)
        d.grains(p,n,grain_colors,size=(.85,3.4),facets=True,alpha=.52)
        return p

    layer(144,247,"#d8bc97","#b69a7b",540,
          ("#b8a187","#ceb28e","#edcfaa","#c7a382"))
    layer(247,330,"#e9d8b7","#c3af8b",360,
          ("#d6c3a3","#f8efd9","#baa589"))
    layer(330,466,"#f2eadb","#c1ad9c",150,
          ("#ead7bd","#f9f4e9","#d7c5ab"))
    d.rect(430,333,299,129,"#b8dde4",alpha=.19)
    d.text(79,173,"支撑与底层",12,"#6e543d",ha="left",fontweight="bold")
    d.text(79,277,"地仗层",12,"#6e543d",ha="left",fontweight="bold")
    d.text(79,351,"颜料层",12,"#765444",ha="left",fontweight="bold")
    d.line((424,143),(424,485),"#879ca0",.9,linestyle="--")

    # Binder strands (explicit curved paths, not a polymer molecular lattice).
    left_strands=[
      [(82,414),(133,456),(185,369),(225,413),(282,459),(323,367),(394,414)],
      [(102,450),(170,392),(227,454),(274,399),(335,355),(368,438),(404,447)],
      [(142,375),(188,424),(205,411),(226,443),(268,472),(300,415),(341,378)],
    ]
    wet_strands=[
      [(450,390),(502,435),(536,416),(577,390),(617,366),(654,412),(704,411)],
      [(460,453),(500,395),(545,475),(590,441),(638,399),(677,467),(710,453)],
      [(478,355),(493,393),(529,370),(566,402),(607,445),(653,406),(685,352)],
    ]
    for strand in left_strands+wet_strands:
        filament(d,strand,color=rose,line_width=3.0,alpha=.92)

    # Individual pigment particles. Spheres are visual tokens for grains,
    # not crystal structures or scaled atoms.
    for x,y,r,k in [(130,438,18,0),(201,401,22,1),(267,445,16,0),(337,418,24,1),
                    (384,450,13,0),(160,382,13,1),(287,375,12,0),
                    (465,423,16,0),(520,443,21,0),(590,413,24,1),(660,443,15,0),
                    (710,385,13,1),(500,376,14,1),(650,370,16,1)]:
        shaded_sphere(d,(x,y),r,color=("#b97252",oxide)[k],steps=32)

    # Curved liquid film and a connected pore path. The arrows are a chosen
    # conceptual direction only, not simulated transport or concentration.
    water=[(433,474),(504,493),(565,470),(609,481),(651,490),(695,470),(729,483)]
    filament(d,water,color="#91c5da",line_width=9,alpha=.55,sheen=.55)
    filament(d,[(557,478),(550,444),(586,382),(560,354),
                (536,325),(550,289),(575,266),
                (591,245),(575,218),(602,205)],color="#86c2d7",line_width=12,alpha=.52,sheen=.60)
    filament(d,[(559,355),(590,315),(612,350),(635,315)],color="#86c2d7",line_width=6,alpha=.45)
    for i,(x,y,r) in enumerate([(557,453,5),(568,410,6),(553,371,5),(563,324,6),
                              (563,281,6),(581,249,5),(588,224,5),(600,342,5),(628,322,5)]):
        shaded_sphere(d,(x,y),r,color=teal if i%2 else blue,steps=24)
    curved_flow(d,[(565,468),(519,430),(591,400),(568,360)],line_color=teal,line_width=1.85,arrow_size=12)
    curved_flow(d,[(561,330),(544,279),(604,264),(595,218)],line_color=teal,line_width=1.85,arrow_size=12)
    # Pore positions are illustrative; no measured porosity.
    for x,y,wx,hy in [(232,304,25,8),(312,265,32,11),(189,210,23,10),(390,197,31,7),
                       (495,304,24,8),(625,276,27,10),(690,214,29,12),(661,188,19,6)]:
        d.oval(x,y,wx,hy,"#c1aa8c",edge="#b09579",lw=.4,alpha=.65)

    # Top environment callouts, outcome local candidate shell.
    d.text(558,505,"H₂O / 水膜",11,teal,fontweight="bold")
    d.arrow((560,498),(562,481),teal,1.2,size=10)
    d.text(617,282,"孔隙液相",11,teal,ha="left")
    d.line((612,282),(587,273),teal,.85)
    # Mark a discrete possible reaction interface near a grain.
    d.oval(590,413,57,57,"none","#367d8e",1.4,linestyle="--")
    d.oval(559,355,47,47,"none","#367d8e",1.15,linestyle="--")
    d.text(617,448,"A",11,teal,fontweight="bold")
    d.text(600,378,"B",11,teal,fontweight="bold")

    # Inset callout guides are behind the inset panel; they point to the
    # actual source regions without pretending the illustration is a micrograph.
    d.path([(618,413),(685,448),(727,461),(789,467)],[1,4,4,4],edge="#7d9a9e",lw=1.05,linestyle="--")
    d.path([(581,355),(703,346),(746,276),(789,243)],[1,4,4,4],edge="#7d9a9e",lw=1.05,linestyle="--")

    d.rect(786,354,366,225,"#f4f8f8","#c4d9d9",r=15)
    d.text(805,558,"A  颗粒边界与局部液相",15,ink,ha="left",fontweight="bold")
    # Draw an expanded grain/solution interface with a diffuse outer zone.
    d.oval(897,456,155,141,"#d4e9eb","#a2c6cd",.8)
    d.oval(887,456,127,119,"#b9d6d8","#7ba4ae",.7)
    shaded_sphere(d,(875,456),51,color="#ac6c50",steps=48)
    filament(d,[(934,508),(973,486),(924,450),(955,425)],color="#81bcd1",line_width=7,alpha=.61)
    for x,y,r,c in [(936,495,7,blue),(943,469,6,teal),(934,442,5,blue),(955,421,6,teal)]:
        shaded_sphere(d,(x,y),r,color=c,steps=30)
    curved_flow(d,[(946,483),(997,480),(994,445),(965,432)],line_color=teal,line_width=1.6,arrow_size=11)
    d.text(1029,509,"颗粒本体",11,ink,ha="left")
    d.line((1022,502),(913,479),grey,.75)
    d.text(1029,477,"界面区域",11,ink,ha="left")
    d.line((1022,470),(952,463),grey,.75)
    d.text(1029,434,"可迁移组分",11,teal,ha="left")
    d.line((1022,427),(958,427),teal,.75)
    d.text(805,374,"需用物相、价态与空间分布证据检验",10.5,grey,ha="left")

    d.rect(786,131,366,198,"#faf6f1","#ddcbbf",r=15)
    d.text(805,307,"B  胶结介质、孔隙与连通路径",15,ink,ha="left",fontweight="bold")
    for pts in [
      [(810,254),(874,292),(905,203),(967,245),(1020,282),(1078,212),(1125,259)],
      [(817,215),(877,173),(939,260),(974,202),(1023,162),(1061,257),(1125,206)],
      [(848,277),(869,227),(894,225),(912,199),(937,169),(954,224),(980,275)],
    ]:
        filament(d,pts,color=rose,line_width=3.6,alpha=.95)
    filament(d,[(807,237),(873,211),(907,259),(969,235),
                (1022,219),(1077,241),(1129,225)],color="#8ec4d8",line_width=11,alpha=.55,sheen=.5)
    for x,y,r in [(841,230,6),(883,233,5),(931,240,7),(990,229,6),(1046,233,6),(1090,230,5)]:
        shaded_sphere(d,(x,y),r,color=teal,steps=27)
    curved_flow(d,[(826,237),(905,210),(950,259),(993,235),
                   (1035,208),(1076,243),(1114,230)],line_color=teal,line_width=1.75,arrow_size=12)
    d.text(805,151,"胶结网络/孔隙连通性：示意，不代表实测结构",10.3,grey,ha="left")

    # Compact legend: unchanged palette and captions at presentation scale.
    d.line((48,109),(1152,109),"#cfdddd",.8)
    shaded_sphere(d,(68,80),11,color=oxide)
    d.text(84,80,"颜料颗粒",11,ink,ha="left")
    filament(d,[(196,80),(202,93),(214,67),(220,80)],color=rose,line_width=3.3)
    d.text(236,80,"胶结介质",11,ink,ha="left")
    filament(d,[(374,80),(386,90),(394,70),(409,80)],color="#8ec4d8",line_width=7,alpha=.6)
    d.text(425,80,"水膜/液相",11,ink,ha="left")
    shaded_sphere(d,(568,80),7,color=teal)
    d.text(581,80,"可迁移组分",11,ink,ha="left")
    d.arrow((743,80),(781,80),teal,1.5,size=11)
    d.text(796,80,"假设的迁移方向",11,ink,ha="left")
    d.text(48,35,"绘图中的层厚、颗粒大小、网络、迁移方向均为解释性示意；未输入实测物相或速率，不用于定量。",10.5,grey,ha="left")
    return d


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out",type=Path,default=here.parent/"images")
    ap.add_argument("--review-dir",type=Path,help="可选：最终渲染像素审阅输出目录")
    ap.add_argument("--text-review-dir",type=Path,help="可选：标注文字几何审阅输出目录")
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    d=draw()
    stem=Path(__file__).stem
    paths={ext:d.save(args.out/f"{stem}.{ext}",dpi=360) for ext in ("png","svg","pdf")}
    print(paths)
    print("geometry audit:",pf.check_quality(d)["counts"])
    if args.text_review_dir:
        # Drawing.save 已应用 PlotForge 字体；按 PNG 的 DPI 测量真实文本框。
        text_report=pf.review_text_layout(d,args.text_review_dir,dpi=360)
        print("text audit:",text_report["counts"],text_report["marked_preview"])
        for issue in text_report["issues"]:
            print(issue["code"],issue["text_ids"],issue.get("texts",issue.get("text")))
    if args.review_dir:
        result=review_image(paths["png"],args.review_dir,regions={
            "层间材料与润湿界面":(.05,.26,.61,.80),
            "颗粒界面放大A":(.65,.14,.97,.50),
            "胶结网络局部B":(.65,.51,.97,.81),
        })
        print("visual review:",result["locations"],result["contact_sheet"])


if __name__=="__main__":
    main()
