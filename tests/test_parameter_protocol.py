"""Protocol coverage, real defaults and agreement with actual plotting entry points."""
import inspect
import json
from pathlib import Path

import numpy as np
import pytest

import plotforge as pf
from plotforge.core.api import schema
from plotforge.catalog.schema import SHAPES


def test_protocol_coverage_and_defaults():
    names = pf.recommend()
    from plotforge.catalog.advanced import METHODS as ADVANCED_METHODS
    assert len(names) == len(SHAPES) == 95 + len(ADVANCED_METHODS)
    assert set(ADVANCED_METHODS) <= set(names)
    assert set(names) == set(SHAPES)
    for name in names:
        s = schema(name)
        assert s["schema_version"] == 1
        assert s["data_shapes"] and s["input_alternatives"]
        assert s["constraints"]
        json.dumps(s, allow_nan=False)
        assert s == pf.parameters(name)["protocol"] == pf.describe(name)["protocol"]
        params = inspect.signature(getattr(pf.Plotter, name)).parameters
        for k, p in params.items():
            if k == "self" or p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
                continue
            item = s["parameters"][k]
            assert item["required"] == (p.default is p.empty)
            if p.default is p.empty:
                assert item["default_kind"] == "absent"
            elif isinstance(p.default, (bool, float, int, str)) or p.default is None:
                assert item["default_kind"] == "literal"
                assert item["default"] == p.default
            assert all(a not in params for a in item["aliases"])
        paths = pf.example_paths(name)
        assert Path(paths["example"]).exists() and Path(paths["preview"]).exists()


def test_semantic_distinctions():
    def arg(method, key):
        return schema(method)["parameters"][key]

    assert arg("line", "marker_size")["unit"] == "pt"
    assert arg("scatter", "point_size")["unit"] == "pt^2"
    assert arg("regression", "confidence")["unit"] == "percent"
    assert arg("regression", "confidence")["preferred_value"]["native_multiplier"] == 100
    assert arg("mean_ci", "samples")["dimensions"] == [["R","N"]]
    assert arg("errorbar", "yerr")["dimensions"] == [[], ["N"], [2,"N"]]
    assert arg("bubble", "size")["preferred"] == "size_values"
    assert arg("bubble", "size")["unit"] != "pt^2"
    assert arg("contour", "z")["dimensions"] == [["R","C"]]
    assert arg("qq", "column_index")["default"] == 1
    assert arg("plot_function", "width_height")["default_kind"] in {"literal","expression"}
    assert schema("change_imshow")["call"].startswith("Plotter.")
    assert [r for r in schema("pca_analysis")["constraints"] if "zero" in r["expression"]]


def test_protocol_plot_and_bad_shape():
    x = [0,1,2]
    a = [[0,1,2], [1,2,3], [2,3,4], [3,4,5]]
    params = schema("mean_ci")["parameters"]
    assert pf.validate("mean_ci", x, a, **{params["confidence"]["preferred"]:.95})
    r = pf.plot("mean_ci", x, a, confidence_level=.95)
    assert r.figure
    with pytest.raises(ValueError, match="samples"):
        pf.validate("mean_ci", x, np.array(a).T)
    assert schema("line", compact=True)["data_shapes"] == schema("line")["data_shapes"]
    assert len(json.dumps(schema("line",compact=True))) < len(json.dumps(schema("line")))
