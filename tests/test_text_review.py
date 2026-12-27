"""Rendered label review must localize geometry without modifying artists."""
import json
from pathlib import Path

import pytest
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image

from plotforge import review_text_layout, Drawing


def figure():
    fig=Figure(figsize=(4,3),dpi=100)
    FigureCanvasAgg(fig)
    return fig,fig.add_axes([.15,.15,.7,.7])


def test_drawn_overlap_canvas_and_nonmutating_preview(tmp_path):
    fig,ax=figure(); canvas=fig.canvas
    first=ax.text(.1,.4,"Hello",fontsize=20)
    second=ax.text(.15,.41,"World",fontsize=20)
    ax.text(.95,.9,"Far right overflow",fontsize=15)
    ax.text(.1,.9,"Hidden",visible=False)
    report=review_text_layout(fig,tmp_path/"a",dpi=200)
    assert fig.canvas is canvas and fig.dpi==100
    assert first.get_position()==(.1,.4) and second.get_text()=="World"
    assert report["source_size_px"]==[800,600]
    assert report["automatic_verdict"] is None
    assert "Hidden" not in [t["text"] for t in report["texts"]]
    assert not any(t["role"]=="tick_label" for t in report["texts"])
    overlap=next(i for i in report["issues"] if i["code"]=="text_overlap")
    assert overlap["severity"]=="warning"
    assert set(overlap["texts"])=={"Hello","World"}
    assert 0<overlap["overlap_ratio"]<=1 and overlap["overlap_area_px2"]>0
    assert next(i for i in report["issues"] if i["code"]=="figure_overflow")["severity"]=="error"
    assert report["counts"]=={"warning":1,"error":1}
    assert json.loads(Path(report["report"]).read_text())["counts"]==report["counts"]
    with Image.open(report["preview"]) as unmarked,Image.open(report["marked_preview"]) as marked:
        assert unmarked.size==marked.size==(800,600)
        assert unmarked.tobytes()!=marked.tobytes()
    with pytest.raises(FileExistsError):
        review_text_layout(fig,tmp_path/"a")


def test_intentional_overlap_and_optional_axes(tmp_path):
    fig,ax=figure()
    one=ax.text(.4,.5,"Layer A",fontsize=14)
    ax.text(.4,.5,"Layer B",fontsize=14)
    ax.set_xlabel("Outside axis but normal")
    ax.text(.1,-.02,"Intended outside axis",clip_on=False)
    report=review_text_layout(fig,check_axes=True,ignore_pairs=[("Layer B","Layer A")])
    assert not any(i["code"]=="text_overlap" for i in report["issues"])
    extent=[i for i in report["issues"] if i["code"]=="axes_overflow"]
    assert len(extent)==1 and extent[0]["text"]=="Intended outside axis"
    assert extent[0]["severity"]=="warning"
    report=review_text_layout(fig,ignore=(one,),ignore_texts=["Layer B"],include_ticks=True)
    texts=report["texts"]
    assert any(t["role"]=="tick_label" for t in texts)
    assert not any(t["text"] in ("Layer A","Layer B") for t in texts)
    assert not any(i["code"]=="axes_overflow" for i in report["issues"])


def test_clip_annotation_arrow_and_table():
    fig,ax=figure()
    ax.text(.98,.1,"Clipped by axes",clip_on=True)
    ax.annotate("Small",(.1,.1),xytext=(.8,.85),arrowprops={"arrowstyle":"->"})
    ax.text(.25,.45,"Independent label")
    table=ax.table(cellText=[["Table entry"]],bbox=[.15,.65,.15,.1])
    report=review_text_layout(fig,tight_export=True)
    assert any(i["code"]=="clip_overflow" and i["severity"]=="error" for i in report["issues"])
    assert any(t["role"]=="table_label" and t["text"]=="Table entry" for t in report["texts"])
    assert not any(i["code"]=="text_overlap" and "Independent label" in i.get("texts",[]) for i in report["issues"])
    assert all(i["severity"]=="warning" for i in report["issues"] if i["code"]=="figure_overflow")


def test_truncation_validation_and_drawing(tmp_path):
    d=Drawing(300,200)
    for i in range(4):
        d.text(100,100,f"{i}: same location",14,"black")
    report=review_text_layout(d,max_issues=1)
    assert report["truncated"] and report["counts"]["warning"]==6
    assert len(report["issues"])==1
    for kwargs,name in [({"overlap_ratio":0},"overlap_ratio"),({"ignore_pairs":["bad"]},"ignore_pairs"),
                        ({"dpi":600,"max_pixels":100},"max_pixels"),({"ignore":"missing"},"ignore")]:
        with pytest.raises((ValueError,TypeError),match=name):
            review_text_layout(d,**kwargs)
