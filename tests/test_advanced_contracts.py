"""Integration tests for the 32-item scientific-plotting expansion.

Keep entry-point, catalog, schema and parameter diagnostics connected; each
discipline has additional numerical/rendering regression tests.
"""
import numpy as np
import pytest
import plotforge as pf
from plotforge.catalog.advanced import METHODS, EXAMPLES


@pytest.mark.parametrize("method,args,kwargs,parameter", [
    ("chromaticity", ([.9], [.5]), {}, "x"),
    ("harris", (["A","B"], ["B","A"]), {}, "younger"),
    ("geochemical_spider", (["Fe", "Cu"], [1,2], [1,0]), {}, "reference"),
    ("classification", ([.3],[.4], {"A":[[0,0],[1,0]]}, "Test only"), {}, "regions"),
    ("stereonet", ([50],[99]), {}, "dip"),
    ("ipf_key", ([0,1],[0,1], ["red"], "external test"), {}, "colors"),
    ("crystal_cell", (np.zeros((3,3)), [[0,0,0]], ["A"]), {}, "cell"),
    ("crystal_morphology", ([[0,0,0],[1,0,0],[0,1,0]], [[0,1,9]]), {}, "faces"),
    ("nyquist", ([1+2j,2+4j],), {"frequency":[10]}, "frequency"),
    ("taylor", ([1,2,3], [1,2]), {}, "predicted"),
    ("calibration", ([0,1], [.2,1.5]), {}, "y_score"),
    ("acf", ([2,2,2],), {}, "values"),
    ("kaplan_meier", ([1,2],[0,2]), {}, "events"),
    ("influence", ([.2,1.2],[1,2],[.1,.2]), {}, "leverage"),
    ("contour_funnel", ([.2,.3],[.1,0]), {}, "standard_errors"),
    ("functional_boxplot", ([0,1,2], [[1,2],[3,4]]), {}, "samples"),
    ("mosaic", ([[1,-1],[2,3]],), {}, "values"),
    ("shap_waterfall", (.2,[.3,-.1],["A"]), {}, "labels"),
    ("det", ([1,1],[.2,.8]), {}, "y_true"),
    ("voronoi", ([[0,0],[0,0]],), {}, "points"),
    ("windrose_speed", ([0,90], [2,-1]), {}, "speed"),
    ("wind_barbs", ([[0,0],[1,1]], [1],[1]), {}, "u"),
    ("weather_stations", ([[0,0]],), {"coordinate_system":"unknown"}, "coordinate_system"),
    ("voxels", (np.full((2,2,2),2),), {}, "occupied"),
    ("trisurface", ([0,1,0],[0,0,1],[1,2,3]), {"triangles":[[0,1,8]]}, "triangles"),
])
def test_preflight_specific_parameters(method, args, kwargs, parameter):
    report = pf.diagnose(method, *args, **kwargs)
    assert report["ok"] is False, report
    error = report["error"]
    assert parameter in error["parameter"], error
    assert error.get("expected") and error.get("actual") and error.get("suggestion"), error


def test_expansion_search_and_schema():
    assert len(METHODS) == 25 and len(EXAMPLES) == 7
    for name,m in METHODS.items():
        assert pf.search(name, kind="plot")[0] == name
        assert pf.search(m["synonyms"].split()[0], kind="plot")[0] == name
        compact=pf.schema(name,compact=True)
        assert compact["data_shapes"] == m["shapes"]
        assert compact["constraints"]
    for name in EXAMPLES:
        assert pf.search(name,kind="example")[0] == name
        info = pf.example_info(name)
        assert info["plot_method"] is None
        assert info["guide"] == "docs/DRAWING_ADVANCED.md"
        assert info["components"] and all(c["method"].startswith("Drawing.") and c["signature"] for c in info["components"])
