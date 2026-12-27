"""专用统计图数值与具名错误测试。"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest
from plotforge.charts.statistical.advanced import StatisticalAdvanced, validate_advanced
from plotforge.data.errors import ParameterError
import plotforge as pf

@pytest.fixture
def p():
    yield StatisticalAdvanced(show=False,result="unified")
    plt.close("all")

def test_taylor_identity(p):
    x=[-2,-1,1,2]
    r=p.plot_taylor(x,[x,[2,1,-1,-2]], normalize=True,save_path=False)
    s=r.statistics
    np.testing.assert_allclose(s["correlation"],[1,-1])
    np.testing.assert_allclose(s["centered_rmse"],[0,2*np.std(x)])
    assert len(r.axes)==1

def test_calibration_edges_and_empty(p):
    s=p.plot_calibration([0,1,0,1],[0,.25,.75,1],bins=4,save_path=False).statistics
    assert s["counts"]==[1,1,0,2]
    assert s["mean_probability"][2] is None
    assert s["positive_fraction"]==[0.,1.,None,.5]

def test_calibration_quantile_ties(p):
    s=p.plot_calibration([0,1,0,1],[.6]*4,bins=10,strategy="quantile",save_path=False).statistics
    assert sum(s["counts"])==4 and len(s["edges"])<11

def test_acf_fixed_denominator(p):
    s=p.plot_acf([1,2,3,4],max_lags=3,save_path=False).statistics
    np.testing.assert_allclose(s["acf"],[1,.25,-.3,-.45])
    assert s["white_noise_ci"]>0

def test_km_right_censor_tie(p):
    s=p.plot_kaplan_meier([1,1,2,3],[1,0,0,1],save_path=False).statistics
    assert s["at_risk"]==[4,2,1]
    assert s["events"]==[1,0,1]
    assert s["censored"]==[1,1,0]
    np.testing.assert_allclose(s["survival"],[.75,.75,0])
    assert s["lower"][0] < .75 < s["upper"][0]

def test_km_no_event(p):
    s=p.plot_kaplan_meier([1,2],[0,0],confidence_level=None,save_path=False).statistics
    assert s["survival"]==[1.,1.] and s["lower"] is None

def test_influence(p):
    s=p.plot_influence([.1,.2,.3],[1,-.5,2],[.02,.3,.1],annotate_top=1,save_path=False).statistics
    assert s["annotated"]==[1] and s["point_areas"][1]==420

def test_funnel(p):
    s=p.plot_contour_funnel([0,1.96],[1,1],save_path=False).statistics
    np.testing.assert_allclose(s["normal_approximation_p"],[1,.05],atol=1e-4)

def test_functional_mbd(p):
    s=p.plot_functional_boxplot([0,1],[[-1,-1],[0,0],[1,1]],save_path=False).statistics
    np.testing.assert_allclose(s["depth"],[2/3,1,2/3])
    assert s["median_index"]==1 and s["central_indices"]==[1,0]

def test_mosaic_area(p):
    r=p.plot_mosaic([[1,3],[0,4]],save_path=False)
    assert len(r.axes[0].patches)==3
    np.testing.assert_allclose([a.get_width()*a.get_height() for a in r.axes[0].patches],[.125,.375,.5])
    assert r.statistics["total"]==8

def test_shap_waterfall(p):
    s=p.plot_shap_waterfall(.2,[.1,-.4,.6],["A","B","C"],max_display=2,save_path=False).statistics
    assert len(s["labels"])==2
    assert np.isclose(s["output"],.5)

def test_det_original_rates(p):
    s=p.plot_det([0,0,1,1],[0,.2,.8,1],save_path=False).statistics
    assert len(s["fnr"])==len(s["fpr"]) and all(v>=0 and v<=1 for v in s["fnr"]+s["fpr"])

@pytest.mark.parametrize("name,args,kw,parameter",[
 ("taylor",([0,1],[1,1]),{},"observed"),
 ("calibration",([0,1],[-.1,1]),{},"y_score"),
 ("acf",([1,2],),{"max_lags":2},"max_lags"),
 ("kaplan_meier",([1,2],[0,2]),{},"events"),
 ("influence",([.1],[2],[-1]),{},"cooks_distance"),
 ("contour_funnel",([1],[0]),{},"standard_errors"),
 ("functional_boxplot",([1,0],[[1,2],[2,3]]),{},"samples"),
 ("mosaic",([[1,-2]],),{},"values"),
 ("shap_waterfall",(0,[1],["A","B"]),{},"labels"),
 ("det",([0,0],[.1,.2]),{},"positive"),
])
def test_named_errors(p,name,args,kw,parameter):
    with pytest.raises(ParameterError) as exc:
        getattr(p,"plot_"+name)(*args,save_path=False,**kw)
    assert parameter in exc.value.parameter
    diagnostic=pf.diagnose(name,*args,**kw)
    assert not diagnostic["ok"] and parameter in diagnostic["error"]["parameter"]

def test_advanced_validate_preflight():
    with pytest.raises(ParameterError):
        validate_advanced("plot_kaplan_meier",{"durations":[0],"events":[2]})
    validate_advanced("plot_kaplan_meier",{"durations":[0],"events":[1]})

def test_public_entry_and_diagnose():
    r=pf.plot("calibration",[0,1],[.1,.9],bins=2,save_path=False)
    assert r.statistics["counts"]==[1,1]
    e=pf.diagnose("calibration",[0,1],[.1,1.9])
    assert not e["ok"] and "y_score" in e["error"]["parameter"]
