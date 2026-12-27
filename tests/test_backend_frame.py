"""Seaborn's despine defaults must not override PlotForge Cartesian style."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
import plotforge as pf


def _assert_frame(ax):
    assert all(ax.spines[k].get_visible() for k in ("top", "right", "bottom", "left"))
    for axis in (ax.xaxis, ax.yaxis):
        for tick in axis.get_major_ticks():
            if tick.tick1line.get_visible() or tick.tick2line.get_visible():
                assert tick.get_tickdir() == "in"


@pytest.mark.parametrize("method,args",[
    ("correlation",(pd.DataFrame({"a":[1,2,3],"b":[3,2,1]}),)),
    ("contingency",(["a","a","b"],["x","y","y"])),
])
def test_backend_matrix_frame(method,args):
    r=pf.plot(method,*args, config="journal_inward")
    _assert_frame(r.axes[0])
    plt.close(r.figure)


def test_backend_heatmap_frame():
    p=pf.Plotter(title="Matrix",data_df=pd.DataFrame([[1,3],[4,2]]),
                 style=pf.theme("journal_inward"),show=False)
    p.plot_heatmap(save_path=False)
    _assert_frame(p.last_figure.axes[0])
    plt.close("all")


def test_backend_joint_frame():
    rng=np.random.default_rng(26)
    df=pd.DataFrame({"x":rng.normal(size=40),"y":rng.normal(size=40),
                     "category":np.repeat(["A","B"],20)})
    p=pf.Plotter(title="Joint",data_df=df,style=pf.theme("journal_inward"),show=False)
    p.plot_jointdistribution(category="category",save_path=False)
    for ax in p.last_figure.axes: _assert_frame(ax)
    plt.close("all")


def test_backend_explicit_open_frame():
    r=pf.plot("correlation",pd.DataFrame({"a":[1,2,3],"b":[3,2,1]}),
              config="journal_outward")
    ax=r.axes[0]
    assert not ax.spines["top"].get_visible() and not ax.spines["right"].get_visible()
    plt.close(r.figure)
