import json
import numpy as np
import pytest
import plotforge as pf

@pytest.mark.parametrize("name,args,kwargs,parameter", [
    ("nested_circles", (["A", np.nan], ["x", "y"], [2, 3]), {}, "groups"),
    ("manhattan", (["A", np.nan], [0, 1], [.1, .2]), {}, "groups"),
    ("polar_heatmap", ([[1, 2], [3, 4]],), {"colorbar_min":99}, "colorbar_min"),
    ("polar_heatmap", ([[1, 2], [3, 4]],), {"colorbar_max":-1}, "colorbar_max"),
    ("polar_heatmap", ([[1, 2]],), {"gap":"large"}, "gap"),
    ("polar_heatmap", ([[1, 2]],), {"colormap":"virids"}, "colormap"),
    ("volcano", ([1,2],[0,.5]), {}, "p_values"),
    ("manhattan", (["a"], [-1], [.1]), {}, "positions"),
    ("nested_circles", (["a"], ["x"], [0]), {}, "values"),
    ("network", ([[0,1],[1,0]],), {"threshold":"high"}, "threshold"),
    ("line", ([1,2],[1]), {}, "x, y"),
    ("line", ([1,2],[1,3]), {"line_wdth":2}, "line_wdth"),
    ("line", ([1,2],[1,3]), {"style":{"line_wdth":2}}, "style.line_wdth"),
    ("line", ([1,2],[1,3]), {"config":{"frame":{"direcion":"in"}}}, "frame.direcion"),
    ("line", ([1,2],[1,3]), {"config":{"canvas":{"size":"large"}}}, "canvas.size"),
    ("line", ([1,2],[1,3]), {"config":{"canvas":{"palette":["not-a-color"]}}}, "canvas.palette"),
    ("line", ([1,2],[1,3]), {"config":{"canvas":{"gradient":123}}}, "canvas.gradient"),
    ("line", ([1,2],[1,3]), {"config":{"frame":{"direction":"left"}}}, "frame.direction"),
    ("line", ([1,2],[1,3]), {"config":{"x":{"step":-1}}}, "x.step"),
    ("line", ([1,2],[1,3]), {"style":7}, "style"),
])
def test_diagnose_actionable(name,args,kwargs,parameter):
    report=pf.diagnose(name,*args,**kwargs)
    json.dumps(report, allow_nan=False)
    assert not report["ok"]
    error=report["error"]
    assert parameter in error["parameter"]
    assert error["expected"] and error["actual"] and error["suggestion"]
    with pytest.raises((ValueError,TypeError),match=parameter):
        pf.plot(name,*args,**kwargs)

def test_success_and_presentation_themes():
    assert pf.diagnose("line",[1,2],[2,3])["ok"]
    assert pf.validate("polar_heatmap",[[1,1]])
    assert pf.settings(preset="journal_inward").frame.direction=="in"
    assert pf.settings(preset="journal_inward").frame.top
    assert pf.settings(preset="journal_outward").frame.direction=="out"


def test_historical_validator_and_group_type():
    bad=pf.diagnose("mean_ci",[0,1,2],[[1,2],[3,4]])
    assert not bad["ok"] and "samples" in bad["error"]["parameter"]
    json.dumps(bad,allow_nan=False)
    r=pf.plot("manhattan",[1,"1"],[0,0],[.1,.2])
    assert len(r.axes[0].collections)==2
    r=pf.plot("nested_circles",[1,"1"],["x","y"],[2,3])
    assert len(r.axes[0].patches)==4
