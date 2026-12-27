"""AI-facing aliases, structural validation, and semantic search regression."""
import inspect
import numpy as np
import pandas as pd
import pytest
import plotforge as pf
from plotforge.data.naming import aliases_for


@pytest.mark.parametrize("query,variables,expected", [
    ("三种成分的比例", "QQQ", "plot_ternary"),
    ("时间序列均值及误差带", "TQ", "plot_mean_ci"),
    ("PCA score plot", None, "pca_analysis"),
    ("scatter regression", "QQ", "plot_regression"),
    ("配对测量一致性", "QQ", "plot_bland_altman"),
    ("相关系数矩阵", "M", "plot_correlation"),
    ("预测分类混淆矩阵", "M", "plot_confusion"),
    ("累计概率分布", "Q", "plot_ecdf"),
    ("气泡矩阵", "TCQ", "plot_bubble_matrix"),
    ("带误差带的多组折线图", None, "error_band"),
    ("多子图使用一根颜色条的组合", None, "shared_scale"),
    ("照片透视校正", "I", "image_comparison"),
    ("显著性比较", None, "significance"),
])
def test_natural_search(query, variables, expected):
    assert pf.search(query, variables=variables)[0] == expected


def test_alias_catalog():
    for name in pf.recommend():
        method = getattr(pf.Plotter, name)
        native = inspect.signature(method).parameters
        card = pf.describe(name)
        assert card["parameter_aliases"] == aliases_for(method)
        assert all(k in native for k in card["preferred_parameters"].values())
        assert all(k in native for k in card["parameter_aliases"].values())
    assert "point_area" not in pf.parameters("bubble")["preferred"]
    assert pf.parameters("bubble")["preferred"]["size_values"] == "size"
    assert pf.parameters("mean_ci")["input_shapes"]["samples"].startswith("(R,N)")


def test_line_alias_artists():
    x, y = [0, 1, 2], [1, 4, 3]
    old = pf.plot("line", x, y, style={"linewidth":2.5,"color":"red","markersize":7}, marker="o")
    new = pf.plot("line", x, y, line_width=2.5,line_color="red",marker_size=7,marker="o")
    for r in (old, new):
        a = r.axes[0].lines[0]
        assert a.get_linewidth() == 2.5
        assert a.get_markersize() == 7
        from matplotlib.colors import to_rgba
        assert to_rgba(a.get_color()) == to_rgba("red")
    step = pf.Plotter(show=False, result="unified").plot_step(x,y,line_width=3)
    assert step.axes[0].lines[0].get_linewidth() == 3


def test_area_and_marker_units():
    x, y = [0,1,2],[1,3,2]
    sc = pf.plot("scatter", x,y,point_area=49,marker="s")
    assert sc.axes[0].collections[0].get_sizes()[0] == 49
    eb = pf.plot("errorbar", x,y,yerr=.1,marker_size=7,line_width=2)
    assert eb.axes[0].lines[0].get_markersize() == 7
    reg = pf.plot("regression", x,y,point_area=49,confidence_level=.9,bootstrap=20)
    assert reg.data["confidence"] == 90
    ci = pf.plot("mean_ci", x,np.asarray([[1,2,3],[2,3,4]]),confidence_level=.9)
    assert ci.data["confidence"] == .9
    bars = pf.plot("grouped_bar", ["A","B"],[[1,2]],bar_width=.4)
    assert bars.data["width"] == .4
    bubble = pf.plot("bubble", x,y,size_values=[1,2,3],max_point_area=90,
                     color_values=[2,3,4],colormap="Blues")
    assert max(bubble.axes[0].collections[0].get_sizes()) == 90


def test_collision_and_confidence():
    for kwargs in ({"line_width":2,"linewidth":3}, {"line_width":2,"style":{"lw":3}}):
        with pytest.raises(ValueError, match="重复"):
            pf.validate("line", [1,2], [2,3], **kwargs)
    with pytest.raises(ValueError, match="比例"):
        pf.validate("regression", [1,2],[2,3],confidence_level=95)
    assert pf.validate("regression", [1,2],[2,3],confidence=95)


@pytest.mark.parametrize("method,args,kw", [
    ("mean_ci", ([1,2,3], [[1,2],[3,4],[5,6]]), {}),
    ("band", ([1,2],[3,4],[2], [5,6]), {}),
    ("band", ([1,2],[3,4],[4,5], [2,3]), {}),
    ("errorbar", ([1,2],[3,4]), {"yerr":[1,2,3]}),
    ("errorbar", ([1,2],[3,4]), {"yerr":-.5}),
    ("ternary", ([[1,2],[3,4]],), {}),
    ("ternary", ([[1,2,-1]],), {}),
    ("surface", ([1,2,3],[1,2],np.zeros((3,2))), {}),
    ("wireframe", ([1,2,3],[1,2],np.zeros((3,2))), {}),
    ("quiver", ([1,2,3],[1,2],np.zeros((3,2)),np.zeros((2,3))), {}),
    ("stackarea", ([1,2,3], [[1,2],[3,4]]), {}),
    ("panels", ([1,2,3], [[1,2],[3,4]]), {}),
    ("bland_altman", ([1,2],[1]), {}),
    ("bubble_matrix", ([[1,2],[3,4]],), {"rows":["A"]}),
    ("scatter3d", ([1,2],[3,4],[5]), {}),
])
def test_bad_shapes(method,args,kw):
    with pytest.raises(ValueError):
        pf.validate(method,*args,**kw)


def test_dates_and_repeated():
    x = pd.date_range("2024-01-01", periods=3).to_numpy()
    a = np.array([[1,2,3],[2,3,4]])
    assert pf.validate("mean_ci",x,a,confidence_level=.95)
    r = pf.plot("mean_ci",x,a,confidence_level=.95)
    assert r.figure is not None


def test_layer_and_drawing_names():
    f = pf.Figure()
    a = f.add_line([0,1], [1,3], style={"line_width":2,"line_color":"navy"}, marker_size=7)
    assert a.get_linewidth() == 2 and a.get_markersize() == 7
    scat = f.add_scatter([0,1], [2,3], point_area=36)
    assert scat.get_sizes()[0] == 36
    b = f.add_bar([0,1],[2,3],bar_width=.4)
    assert b[0].get_width() == pytest.approx(.4)
    f.close()
    d = pf.Drawing(300,200)
    r = d.rect(10,10,100,60,fill_color="white",edge_color="navy",line_width=1.3)
    assert r.get_linewidth() == pytest.approx(1.3)
    t = d.text(100,100,"样品",font_size=14)
    assert t.get_fontsize() == 14
    result = pf.line([0,1],[1,2])
    t2 = result.add_text((0,1),"peak",font_size=13)
    assert t2.get_fontsize() == 13
    with pytest.raises(ValueError, match="重复"):
        d.line((0,0),(1,1),lw=1,line_width=2)


@pytest.mark.parametrize("query,expected", [
    ("帮我画一张热图", "plot_heatmap"),
    ("相关性热图", "plot_correlation"),
    ("气泡图", "plot_bubble"),
    ("饼图", "plot_pie"),
    ("玫瑰图", "plot_rose"),
    ("雷达图", "plot_radar"),
    ("箱型图", "plot_box"),
    ("柱形图", "plot_bars"),
    ("分面图", "plot_panels"),
    ("双Ｙ轴", "plot_dual_axis"),
    ("三列桑基图", "plot_sankey"),
    ("断轴", "broken"),
    ("流程图", "flow"),
    ("反射光路", "reflectance"),
    ("地层柱状图", "stratigraphy"),
    ("散点色标", "axes"),
])
def test_chart_names(query, expected):
    assert pf.search(query)[0] == expected


def test_search_entry_type_and_group():
    assert set(pf.search(kind="plot")) == set(pf.recommend()) - {"change_imshow"}
    assert pf.search(kind="tool") == ("change_imshow",)
    assert pf.search("panels", kind="plot")[0] == "plot_panels"
    assert pf.search("panels", kind="example")[0] == "panels"
    assert pf.search("断轴", kind="example", group="布局")[0] == "broken"
    assert pf.search("相关性热图", group="矩阵", kind="plot")[0] == "plot_correlation"
    assert pf.search(variables="G") == pf.search(group="说明图", kind="example")
    assert not pf.search(variables="G", group="布局")
    with pytest.raises(ValueError, match="kind"):
        pf.search(kind="unknown")
