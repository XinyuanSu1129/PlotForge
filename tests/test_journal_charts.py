"""Check scientific encodings, adapter equivalence and opt-in style extensions."""

import numpy as np
import pandas as pd
import pytest

import plotforge as pf
from plotforge.examples.recipes.regression_fit import experiment


def test_exact_contributions():
    x, shap, interactions, _, pred, model = experiment()
    np.testing.assert_allclose(interactions.sum(axis=2), shap)
    np.testing.assert_allclose(shap.sum(axis=1) + model.intercept_, pred)
    np.testing.assert_allclose(interactions, interactions.swapaxes(1, 2))
    ax = pf.plot("shap_summary", x, shap).axes[0]
    order = np.argsort(-np.abs(shap).mean(axis=0))
    for group, j in zip(ax.collections, order):
        np.testing.assert_allclose(group.get_offsets()[:, 0], shap[:, j])


def test_signed_interactions_exclude_diagonal():
    tensor = [[[4, -2], [-2, 7]], [[5, 1], [1, 8]]]
    dots = pf.plot("interaction_matrix", tensor).axes[0].collections[0]
    np.testing.assert_allclose(dots.get_array(), [1.5])
    assert pf.search("交互作用强度气泡图")[0] == "plot_interaction_matrix"


def test_matrix_and_flows():
    frame = pd.DataFrame({"X": [1, 0, 1, 0], "Y": [1, 1, 1, 0]})
    bars = pf.plot("upset", data=frame).axes[0].patches
    assert [b.get_height() for b in bars] == [2, 1, 1]
    flows = pd.DataFrame(dict(a=["A", "A", "B"], b=["C", "C", "D"], w=[1, 2, 1]))
    ax = pf.plot("sankey", data=flows, source="a", target="b", values="w").axes[0]
    assert len(ax.collections) == 2
    np.testing.assert_allclose([p.get_height() for p in ax.patches], [.75, .25, .75, .25])


def test_sankey_intermediate_flows():
    table = pd.DataFrame(dict(start=["A", "A", "A", "B"], mid=["M"] * 4,
                              end=["X", "X", "Y", "X"], count=[1, 2, 3, 4]))
    result = pf.plot("sankey", data=table, source="start", via="mid", target="end", values="count")
    assert len(result.axes) == 1
    ax = result.axes[0]
    np.testing.assert_allclose([p.get_height() for p in ax.patches], [.6, .4, 1, .7, .3])
    # 同一来源的重复路径合并。经过同一中间节点后，颜色与带宽仍可追溯。
    assert len(ax.collections) == 5
    for band, fraction, origin in zip(ax.collections, [.6, .4, .3, .3, .4], [0, 1, 0, 0, 1]):
        vertices = band.get_paths()[0].vertices
        for x in (vertices[:, 0].min(), vertices[:, 0].max()):
            assert np.ptp(vertices[vertices[:, 0] == x, 1]) == pytest.approx(fraction)
        np.testing.assert_allclose(band.get_facecolor()[0, :3], ax.patches[origin].get_facecolor()[:3])
    assert "plot_sankey" in pf.recommend("CCCQ")


def test_sankey_multiple_stages():
    result = pf.plot("sankey", ["A", "B"], ["A", "A"], [3, 1],
                     via=[["A", "A"], ["C", "D"]], show_values=False)
    ax = result.axes[0]
    assert [t.get_text() for t in ax.texts] == ["A", "B", "A", "C", "D", "A"]
    np.testing.assert_allclose([p.get_height() for p in ax.patches], [.75, .25, 1, .75, .25, 1])


@pytest.mark.parametrize("via", [[], ["A"], ["A", None], [["A"], ["A", "B"]], "A"])
def test_invalid_sankey_stage(via):
    with pytest.raises(ValueError, match="via"):
        pf.validate("sankey", ["A", "B"], ["X", "Y"], [1, 2], via=via)


def test_volcano_and_dependence():
    ax = pf.plot("volcano", [0, -1, 2], [.01, .05, .15]).axes[0]
    assert [len(c.get_offsets()) for c in ax.collections] == [2, 1, 0]
    ax = pf.plot("dependence", [1, 2, 3, 4], [3, 5, 2, 2], bins=2).axes[0]
    np.testing.assert_allclose(ax.lines[-1].get_ydata(), [4, 2])


def test_compatible_extensions():
    args = ([1, 2], [2, 4], [6, 5])
    assert len(pf.plot("dual_axis", *args).axes[0].patches) == 2
    assert len(pf.plot("dual_axis", *args, left_kind="line").axes[0].lines) == 1
    parts = [[1, 1, 3], [5, 1, 3]]
    old = pf.plot("ternary", parts).axes[0].collections[0].get_offsets()
    new = pf.plot("ternary", parts, groups=["a", "b"], cartoon=True, show_ticks=True)
    np.testing.assert_allclose(old, np.vstack([c.get_offsets() for c in new.axes[0].collections]))


@pytest.mark.parametrize("name,args,opts", [
    ("shap_summary", ([[1, 2]], [[3]]), {}),
    ("interaction_matrix", ([[0, 1], [2, 0]],), {}),
    ("dependence", ([1, 2], [1, 2]), dict(color_values=[1])),
    ("sankey", (["a"], ["b"], [-2]), {}),
    ("upset", ([[1, 2]],), {}),
    ("volcano", ([1], [0]), {}),
    ("ternary", ([[1, 2, 3]],), dict(groups=["a", "b"])),
    ("dual_axis", ([1], [2], [3]), dict(left_kind="pie")),
])
def test_preflight(name, args, opts):
    with pytest.raises(ValueError):
        pf.validate(name, *args, **opts)


def test_network_sign_and_threshold():
    a = [[0, -.6, .1], [-.6, 0, .9], [.1, .9, 0]]
    ax = pf.plot("network", a, threshold=.6, line_width=3, negative_color="red").axes[0]
    assert len(ax.lines) == 2
    assert ax.lines[0].get_color() == "red"
    assert ax.lines[0].get_linewidth() == pytest.approx(2)
    assert len(pf.plot("network", a, circular=True).axes[0].patches) == 6


def test_radial_heatmap_and_nested_areas():
    ax = pf.plot("polar_heatmap", [[0, 1], [2, 3]], gap=60).axes[0]
    assert len(ax.patches) == 4
    assert ax.patches[0].get_width() == pytest.approx(np.deg2rad(150))
    ax = pf.plot("nested_circles", ["A", "A"], ["x", "y"], [4, 9]).axes[0]
    outer, first, second = ax.patches
    assert (first.radius / second.radius)**2 == pytest.approx(4/9)
    assert np.linalg.norm(first.center - second.center) >= first.radius + second.radius
    assert np.linalg.norm(second.center - outer.center) + second.radius <= outer.radius


def test_manhattan_and_rank():
    table = pd.DataFrame(dict(block=["b", "a", "b"], x=[3, 2, 5], p=[.01, .1, .001]))
    ax = pf.plot("manhattan", data=table, groups="block", positions="x", p_values="p").axes[0]
    np.testing.assert_allclose(ax.collections[0].get_offsets(), [[0, 2], [2, 3]])
    assert [item.get_text() for item in ax.get_xticklabels()] == ["b", "a"]
    r = pf.plot("stackarea", [1, 2], [[1, 2], [2, 3]], labels=np.array(["b", "a"]))
    assert r.axes[0].get_legend()


@pytest.mark.parametrize("name,args,opts", [
    ("network", ([[1, 0], [1, 1]],), {}),
    ("network", ([[1, 0], [0, 1]],), dict(positions=[[0, 1], [1, 0]], circular=True)),
    ("polar_heatmap", ([[1, 2]],), dict(gap=360)),
    ("polar_heatmap", ([[1, 2]],), dict(rows=["a", "b"])),
    ("nested_circles", (["a"], ["b"], [0]), {}),
    ("manhattan", (["a"], [0], [0]), {}),
])
def test_chart_input_limits(name, args, opts):
    with pytest.raises(ValueError):
        pf.validate(name, *args, **opts)
