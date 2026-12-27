"""Scientific plot frames, inward tick defaults and explicit style opt-outs."""
import matplotlib.pyplot as plt
import plotforge as pf
import pandas as pd
import pytest

def assert_inward_frame(ax):
    assert all(ax.spines[edge].get_visible() for edge in ("top", "bottom", "left", "right"))
    for axis in (ax.xaxis, ax.yaxis):
        for tick in axis.get_major_ticks() + axis.get_minor_ticks():
            assert tick.get_tickdir() == "in"
            assert tick.tick1line.get_visible()
            assert tick.tick2line.get_visible()

@pytest.mark.parametrize("method,kwargs", [
    ("line", {"marker": "o"}),
    ("scatter", {}),
    ("regression", {}),
])
def test_cartesian_default_is_boxed_and_inward(method, kwargs):
    with plt.rc_context({"axes.spines.top": False, "axes.spines.right": False,
                         "xtick.direction": "out", "ytick.direction": "out"}):
        cfg = pf.settings(x={"minor":2}, y={"minor":2})
        result = pf.plot(method, [0,1,2,3,4], [1,2,1.8,4.2,5], config=cfg, **kwargs)
        assert_inward_frame(result.axes[0])
        assert not plt.rcParams["axes.spines.top"]  # scoped configuration did not mutate caller
        plt.close(result.figure)

def test_explicit_outward_ticks_and_hidden_secondary_ticks_preserved():
    result = pf.plot("line", [0,1,2,3], [1,2,4,3],
                     config=pf.settings(preset="journal_outward"))
    ax = result.axes[0]
    for axis in (ax.xaxis, ax.yaxis):
        for tick in axis.get_major_ticks():
            assert tick.get_tickdir() == "out"
            assert not tick.tick2line.get_visible()
    plt.close(result.figure)

def test_special_projections_and_axis_off_not_forced_to_box():
    polar=pf.plot("windrose_speed", [0,90,180,270], [1,2,3,4])
    assert polar.axes[0].name == "polar"
    assert "top" not in polar.axes[0].spines
    plt.close(polar.figure)
    pie=pf.plot("pie", data_dic={"composition":pd.DataFrame([[2,3]],columns=["A","B"])}, labels=["A","B"])
    ax=pie.axes[0]
    assert not ax.axison or len(ax.get_xticks()) == 0
    plt.close(pie.figure)
