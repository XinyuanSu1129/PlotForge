"""Rendering-aware opt-in quality diagnostics and conservative false-positive checks."""
import json
import numpy as np
import pytest
import matplotlib.pyplot as plt
from matplotlib.figure import Figure as MPLFigure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image
import plotforge as pf
from plotforge.core.quality import check_quality
from plotforge.core.result import PlotResult
from plotforge.rendering import Render


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def codes(report):
    return {i["code"] for i in report["issues"]}


def test_broken_drawing_all_issues_and_nonmutation():
    d = pf.Drawing(500, 300)
    a = d.text(150,150,"Caption",font_size=13)
    b = d.text(150,150,"Caption2",font_size=13)
    d.register("a", a)
    d.register("b", b)
    d.text(490,280,"long text overflowing canvas",font_size=11)
    d.text(300,100,"tiny",font_size=5)
    d.rect(470,20,80,50,fill_color="pink")
    d.line((480,15),(530,15))
    pos = [t.get_position() for t in d.ax.texts]
    old_canvas = d.figure.canvas
    report = d.check_quality()
    assert codes(report) >= {"text_overlap", "canvas_overflow", "small_font", "artist_canvas_overflow"}
    assert report["ok"] is False
    assert report["checked"]["texts"] == 4
    assert report["bbox_unit"] == "pt"
    assert report["counts"]["error"] >= 3
    assert report["counts"]["warning"] >= 2
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert d.figure.canvas is old_canvas
    assert [t.get_position() for t in d.ax.texts] == pos
    assert report == d.audit()
    ignored = d.audit(ignore=["b"], ignore_codes=["small_font"])
    assert "text_overlap" not in codes(ignored)
    assert "small_font" not in codes(ignored)
    assert "canvas_overflow" in codes(ignored)


def test_clipped_and_intentional_outside_axis_text():
    fig, ax = plt.subplots(figsize=(6,4))
    ax.set(xlim=(0,10),ylim=(0,10))
    a = ax.text(10.2,5,"clipped",clip_on=True)
    b = ax.text(-.7,5,"unclipped",clip_on=False)
    # Annotation arrow crosses the axis: do not use its arrow bbox as text bbox.
    ax.annotate("point", xy=(2,2), xytext=(8,8),
                arrowprops=dict(arrowstyle="->"), annotation_clip=False)
    r = check_quality(fig)
    assert any(i["code"] == "text_clipped" and i.get("text") == "clipped" for i in r["issues"])
    assert not any(i["code"] == "text_clipped" and i.get("text") == "unclipped" for i in r["issues"])
    assert not any(i["code"] in ("text_overlap","text_clipped") and i.get("text") == "point" for i in r["issues"])


def test_legend_diagnostics_and_external_legend():
    fig, ax = plt.subplots(figsize=(6,4))
    ax.set(xlim=(0,10),ylim=(0,10))
    line, = ax.plot([0,10],[9,9],label="Data",lw=2)
    scatter = ax.scatter([8,9],[9,9],label="Points")
    ax.bar([8.5],[9.9],width=.5,label="Bars")
    leg = ax.legend(loc="upper right")
    data = line.get_xydata().copy()
    offsets = scatter.get_offsets().copy()
    r = check_quality(fig)
    ev = next(i["evidence"] for i in r["issues"] if i["code"] == "legend_obstructs_data")
    assert ev[0]["lines"] == 1 and ev[0]["points"] == 2 and ev[0]["bars"] >= 1
    np.testing.assert_array_equal(line.get_xydata(), data)
    np.testing.assert_array_equal(scatter.get_offsets(), offsets)
    assert "legend_obstructs_data" not in codes(check_quality(fig, check_legend=False))
    leg.remove()
    ax.legend(loc="center left", bbox_to_anchor=(1.1,.5))
    r = check_quality(fig, tight_export=True)
    assert "legend_obstructs_data" not in codes(r)
    assert any(i["code"]=="canvas_overflow" and i.get("role")=="legend"
               and i["severity"]=="warning" for i in r["issues"])
    r = check_quality(fig,tight_export=False)
    assert any(i["code"]=="canvas_overflow" and i.get("role")=="legend"
               and i["severity"]=="error" for i in r["issues"])


def test_normal_figures_clean():
    x,y=[0,1,2],[1,3,2]
    r = pf.line(x,y)
    assert r.check_quality()["ok"] is True
    f = pf.Figure(size=(5,3))
    f.add_line(x,y)
    assert f.audit()["ok"] is True
    d=pf.Drawing(600,300)
    d.rect(10,10,150,100,fill_color="pink")
    d.text(300,150,"Long but legible sample",font_size=12)
    assert d.audit()["ok"] is True
    # Annotation outside axes can be legitimate if not clipped by canvas.
    fig, ax = plt.subplots(figsize=(6,4))
    ax.set_position([.2,.2,.5,.6])
    ax.text(1.05,.5,"Side note",transform=ax.transAxes,clip_on=False)
    assert check_quality(fig)["ok"] is True


def test_layout_inset_and_render_wrapper():
    layout=pf.Layout(1,2,width=220,height=100,margin=20,gap=25)
    ax=layout.panel(0,0)
    bx=layout.panel(0,1)
    ax.plot([0,1],[1,2])
    bx.plot([0,1],[2,1])
    assert layout.check_quality()["checked"]["axes"] == 2
    inset=ax.inset_axes([.2,.5,.4,.4])
    inset.set_axis_off()
    inset.text(.1,.9,"clash",transform=inset.transAxes)
    inset.text(.1,.9,"clash2",transform=inset.transAxes)
    r=layout.audit(prepare=False)
    assert r["checked"]["axes"] == 3
    assert "text_overlap" in codes(r)
    render=Render(Image.new("RGBA",(320,200),"white"), np.eye(4), False)
    render.text(500,100,"caption",font_size=13)
    assert render.audit()["ok"] is True


def test_multi_figure_calculation_and_limits():
    a, b = MPLFigure(figsize=(5,4)), MPLFigure(figsize=(5,4))
    for f in (a,b):
        FigureCanvasAgg(f)
        f.text(.5,.5,"tiny",fontsize=3)
    result=PlotResult((a,b),{},None,())
    report=result.audit(max_issues=1)
    assert report["checked"]["figures"] == 2
    assert report["counts"]["warning"] == 2
    assert report["truncated"] == 1
    assert len(report["issues"]) == 1
    assert result.audit(min_font_pt=0)["ok"]
    empty=PlotResult((),{},None,())
    assert empty.audit()["status"] == "not_applicable"
    assert empty.audit()["ok"] is None
    with pytest.raises(ValueError):
        result.audit(ignore_codes=["unknown"])
    with pytest.raises(ValueError):
        result.audit(ignore=["missing"])
    with pytest.raises(TypeError):
        check_quality(Image.new("RGB",(10,10)))


def test_hidden_axes_ticks_and_decorative_lines():
    fig, ax=plt.subplots(figsize=(5,3))
    ax.set_axis_off()
    ax.text(.5,.5,"visible",fontsize=12)
    ax.tick_params(labelsize=2)
    assert check_quality(fig)["checked"]["texts"] == 1
    assert "small_font" not in codes(check_quality(fig))
    fig,ax=plt.subplots(figsize=(5,3))
    ax.set(xlim=(0,1),ylim=(0,1))
    ax.plot([0,.1],[0,.1],label="Data")
    ax.axhline(.95,color="red")
    ax.legend(loc="upper right")
    # Reference lines use axis mixed transforms, not data coordinates.
    assert "legend_obstructs_data" not in codes(check_quality(fig))
