"""Lightweight overlays, stable limits, diagnostics, multi-panel and network styles."""

import json
import numpy as np
import pytest
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from PIL import Image
import plotforge as pf
from plotforge.annotations import Arrow, Circle, Line


def test_declarative_equivalent_and_saved_once(tmp_path):
    cfg=pf.settings(preset="journal_inward",export={"dpi":80})
    layers=[dict(kind="line",x=[0,1],y=[1,2],line_style="--",name="line"),
            dict(kind="scatter",x=[.5],y=[1.5],point_area=43),
            dict(kind="band",x=[0,1],lower=[.7,1.7],upper=[1.3,2.3],alpha=.4)]
    r=pf.plot("line",[0,1,2],[0,1,2],config=cfg,overlays=layers,save_path=tmp_path)
    assert len(r.axes[0].lines)==2 and r.elements["line"].get_linestyle()=="--"
    assert r.axes[0].get_ylim()[1]<2.3  # overlay doesn't expand limits
    assert len(r.saved_paths)==1
    r.preview(dpi=80)
    r.save(tmp_path/"again.png")
    assert len(r.axes[0].lines)==2
    r.remove("line")
    assert len(r.axes[0].lines)==1
    r.add("line",x=[0,4],y=[0,6],autoscale=True)
    assert r.axes[0].get_xlim()[1]>4
    plt.close("all")


def test_marks_image_inset_and_panels():
    f=pf.Figure(1,2)
    f.add_line([0,1],[0,1],panel=1)
    old=f.axes[1].get_xlim(), f.axes[1].get_ylim()
    a=f.add("circle",center=(.5,.5),radius=.2,panel=1,edge_color="red",name="circle")
    assert a.axes is f.axes[1]
    assert len(f.add(Line((0,0),(1,1),panel=1),Arrow((0,0),(1,1),panel=1)))==2
    f.add("image",source=Image.new("RGBA",(12,12),"red"),bounds=(.1,.6,.2,.2),panel=1)
    child=f.add("inset",panel=1,bounds=[.6,.1,.3,.4],overlays=[dict(kind="bar",x=[1,2],y=[10,20])])
    assert len(child.patches)==2 and child.get_ylim()[1]>20
    assert all(np.allclose(a,b) for a,b in zip(old,(f.axes[1].get_xlim(),f.axes[1].get_ylim())))
    assert f.preview(dpi=60).width>100
    plt.close("all")


def test_overlay_3d_relative_and_native_axes():
    r=pf.plot("scatter3d",[0,1,2],[1,2,3],[4,2,1])
    r.add("circle",center=(.2,.8),radius=.05,coordinates="axes")
    r.add("text",position=(.3,.8),text="2D",coordinates="axes")
    assert r.preview(dpi=60).width>100
    with pytest.raises(pf.ParameterError,match="coordinates"):
        r.add("line",x=[0,1],y=[0,1])
    plt.close("all")


@pytest.mark.parametrize("layer,field",[
    ({"kind":"unknown"},"kind"),
    ({"kind":"line","x":[1,2],"y":[1]},"x, y"),
    ({"kind":"line","x":[1],"y":[1],"line_wdth":2},"line_wdth"),
    ({"kind":"circle","center":[0,1],"radius":-1},"radius"),
    ({"kind":"segment","start":[0],"end":[1,2]},"start"),
    ({"kind":"scatter","x":[1],"y":[1],"point_area":-1},"point_area"),
    ({"kind":"image","source":"no_such_image.png","bounds":[0,0,1,1]},"source"),
    ({"kind":"bar","x":[0],"y":[1],"coordinates":"axes","autoscale":True},"autoscale"),
    ({"kind":"inset","bounds":[0,0,.3,.4],"overlays":[{"kind":"line","x":[1],"y":[1,2]}]},"overlays[0].x, y"),
])
def test_overlay_diagnostics(layer,field):
    d=pf.diagnose("line",[0,1],[0,1],overlays=[layer])
    assert not d["ok"] and field in d["error"]["parameter"] and "overlays[0]" in d["error"]["parameter"]
    json.dumps(d,allow_nan=False)


@pytest.mark.parametrize("circular",[False,True])
def test_edge_styles(circular):
    a=np.array([[0,1,-.5],[1,0,0],[-.5,0,0]])
    layers=[dict(source="A",target="B",line_style="--",line_color="#336699",line_width=2,alpha=.8)]
    r=pf.plot("network",a,labels=["A","B","C"],edge_styles=layers,circular=circular)
    edges=[p for p in r.axes[0].patches if isinstance(p,PathPatch)] if circular else r.axes[0].lines
    assert len(edges)==2 and edges[0].get_linestyle()=="--" and edges[0].get_linewidth()==2
    assert edges[1].get_alpha()==.6
    assert np.array_equal(r.data["values"],a)
    plt.close("all")


def test_bad_edges_and_metadata():
    a=[[0,1,0],[1,0,0],[0,0,0]]
    for style,field in [
        ([dict(source=0,target=2,line_style="--")],"edge_styles[0]"),
        ([dict(source=0,target=1),dict(source=1,target=0)],"edge_styles[1]"),
        ([dict(source=0,target=1,line_width=-1)],"line_width"),
        ([dict(source=0,target=1,line_color="invalid")],"line_color"),
    ]:
        d=pf.diagnose("network",a,edge_styles=style)
        assert not d["ok"] and field in d["error"]["parameter"]
    json.dumps(pf.overlay_schema(),allow_nan=False)
    assert "edge_styles" in pf.schema("network")["parameters"]
    assert pf.schema("network")["overlay_api"]["schema"]=="pf.overlay_schema()"
    assert pf.example_paths("lightweight_overlays")["preview"].is_file()


def test_reference_lines_sector_and_other_marks():
    r=pf.line([0,1,2],[0,1,2])
    h=r.add("hline",y=.5,span=(.1,.8),line_style="--")
    v=r.add("vline",x=1.5,line_style=":")
    np.testing.assert_allclose(h.get_xdata(),[.1,.8])
    np.testing.assert_allclose(h.get_ydata(),[.5,.5])
    np.testing.assert_allclose(v.get_xdata(),[1.5,1.5])
    np.testing.assert_allclose(v.get_ydata(),[0,1])
    r.add("sector",center=(.7,.7),radius=.2,start=10,end=80,width=None,fill_color="#8caaad")
    r.add("angle",center=(.7,.7),radius=.25,start=10,end=80)
    r.add("ellipse",center=(1,1),width=.2,height=.3)
    r.add("arc",center=(1.3,1.3),width=.2,height=.3,theta1=20,theta2=190)
    r.add("bracket",start=(1,.2),end=(1.4,.2),label="Gap")
    r.add("dimension",start=(.1,.1),end=(.5,.1),label="0.4")
    assert r.preview(dpi=60).width>100
    plt.close("all")
