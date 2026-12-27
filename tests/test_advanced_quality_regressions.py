"""Regression tests for data meaning and artist consistency in advanced figures."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
import plotforge as pf

@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")

@pytest.mark.parametrize("index", [[1, 0], [12, 15]])
def test_positional_labels(index):
    labels = pd.Series(["A", "B"], index=index)
    r = pf.plot("weather_stations", [[0,0],[1,1]], coordinate_system="cartesian", station_ids=labels)
    assert [t.get_text() for t in r.axes[0].texts if t.get_text() in ("A","B")] == ["A","B"]
    r = pf.plot("geochemical_spider", ["Cu","Fe"], [[1,2],[3,4]], [1,1], labels=labels)
    assert [l.get_label() for l in r.axes[0].lines if l.get_label() in ("A","B")] == ["A","B"]

@pytest.mark.parametrize("missing", [None, np.nan, pd.NA, np.ma.masked])
def test_harris_missing_identifiers_rejected(missing):
    report = pf.diagnose("harris", ["A",missing], ["B","C"])
    assert not report["ok"] and "younger" in str(report)
    report = pf.diagnose("harris", ["A"], ["B"], nodes=["A","B",missing])
    assert not report["ok"] and "nodes" in str(report)

def test_masked_semantics():
    for value in [3,999]:
        a = np.ma.array([1,2,value,4], mask=[0,0,1,0])
        report = pf.diagnose("acf", a)
        assert not report["ok"] and "values" in str(report)
        v = np.ma.array([[[1,value]]], mask=[[[0,1]]])
        report = pf.diagnose("voxels", v)
        assert not report["ok"] and "occupied" in str(report)
        u=np.ma.array([value,4],mask=[1,0])
        stats=pf.plot("wind_barbs",[[0,0],[1,1]],u,[0,1]).statistics
        assert stats["missing_count"] == 1
        np.testing.assert_allclose(stats["speed"],[np.sqrt(17)])
    # A masked material observation must never enter scientific normalization.
    report = pf.diagnose("geochemical_spider",["Cu","Fe"],np.ma.array([2,999],mask=[0,1]),[1,1])
    assert not report["ok"] and "values" in str(report)
    report=pf.diagnose("nyquist",np.ma.array([1+2j,3+4j],mask=[0,1]))
    assert not report["ok"] and "impedance" in str(report)

@pytest.mark.parametrize("value", [0.,5.,-5.])
def test_constant_voxel_colour(value):
    a=np.ones((2,2,2))
    r=pf.plot("voxels",a,values=a*value)
    m=r.figure.axes[1]._colorbar.mappable
    for c in r.axes[0].collections:
        np.testing.assert_allclose(c.get_facecolors()[0][:3],m.to_rgba(value)[:3])

def test_triangle_extents_exclude_hidden_vertices():
    r=pf.plot("trisurface",[0,1,0,1],[0,0,1,1],[1,2,3,9999],triangles=[[0,1,2],[1,2,3]],mask=[False,True])
    assert max(r.axes[0].get_zlim())<100
    np.testing.assert_array_equal(r.statistics["triangles"],[[0,1,2],[1,2,3]])
    np.testing.assert_array_equal(r.statistics["mask"],[False,True])

def test_crystal_radius_preflight():
    args=(np.eye(3),[[0,0,0]],["C"])
    report=pf.diagnose("crystal_cell",*args,radii={"C":"0.5"})
    assert not report["ok"] and "radii[C]" in str(report)
    assert pf.diagnose("crystal_cell",*args,radii={"C":.5})["ok"]
    pf.plot("crystal_cell",*args,radii={"C":.5})

def test_timing_duplicate_names():
    with pytest.raises(ValueError,match="signals"):
        pf.Drawing(960,330).timing({1:[0,1],"1":[1,0]})

def test_taylor_plotted_units_and_shap_max_display():
    obs=[-4,-2,2,4]
    r=pf.plot("taylor",obs,[[4,2,-2,-4]],normalize=True)
    s=r.statistics
    assert s["plotted_reference_std"]==1
    np.testing.assert_allclose(s["plotted_std"],[1])
    np.testing.assert_allclose(s["plotted_centered_rmse"],[2])
    np.testing.assert_allclose(s["centered_rmse"],[2*np.std(obs)])
    r=pf.plot("shap_waterfall",.2,[.1,-.4,.6],["A","B","C"],max_display=100)
    assert len(r.statistics["labels"])==3
    assert r.statistics["output"]==pytest.approx(.5)
