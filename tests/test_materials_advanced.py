"""Public PlotForge input contracts and scientific drawing entry points."""
import sys
from pathlib import Path
import hashlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import plotforge as pf
from plotforge.charts.specialized.materials_advanced import validate_advanced


CASE_DATA = [
    ("chromaticity", ([.58,.52],[.34,.38]), dict(white_point=(.3127,.3290), color_background=False)),
    ("harris", (["A","B","A"], ["B","C","C"]), dict(nodes=["A","B","C","D"])),
    ("geochemical_spider", (["La","Ce"], [[2,5],[5,10]], {"Ce":5,"La":2}), {}),
    ("classification", ([45,60],[3,6],{"示意": [[40,0],[65,0],[65,9],[40,9]]},"模拟分类"), {}),
    ("stereonet", ([0,90,270],[10,45,85]),dict(bandwidth=20,levels=5)),
    ("ipf_key", ([0,1,0],[0,0,1],["#884444"],"示意"),dict(triangles=[[0,1,2]])),
    ("crystal_cell", (np.eye(3),[[0,0,0],[.5,.5,.5]],["A","B"]),dict(repeats=(2,1,1),bonds=[[0,1]])),
    ("crystal_morphology", ([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],[[0,1,2],[0,1,3],[0,2,3],[1,2,3]]),dict(substrate_z=0)),
    ("nyquist", ([1-1j,2-2j,3-.2j],),dict(frequency=[1000,100,10],fit=[.8+0j,2-1.8j,3+0j],label_indices=[1])),
]


@pytest.mark.parametrize("name,args,kwargs", CASE_DATA)
def test_public_methods(name,args,kwargs):
    assert pf.diagnose(name,*args,**kwargs)["ok"],pf.diagnose(name,*args,**kwargs)
    r=pf.plot(name,*args,**kwargs)
    assert r.axes
    for f in r.figures:
        f.canvas.draw()
        plt.close(f)


def test_reference_geochemical_alignment_and_mask():
    elements,ratio=validate_advanced("plot_geochemical_spider",dict(elements=["La","Ce"],
        values=[[4,0]],reference={"Ce":5,"La":2},below_detection=[[False,True]]))
    np.testing.assert_allclose(ratio,[[2,np.nan]],equal_nan=True)


def test_harris_transitive_reduction_and_isolate():
    n,e,rank=validate_advanced("plot_harris",dict(younger=["A","B","A"],older=["B","C","C"],
                                              nodes=["A","B","C","D"]))
    assert set(e)=={("A","B"),("B","C")} and rank=={"C":0,"D":0,"B":1,"A":2}


def test_cie_table_sha256():
    p=Path(__file__).resolve().parents[1]/"examples/data/cie_cc_1931_2deg.csv"
    assert hashlib.sha256(p.read_bytes()).hexdigest()=="5a3f0582ea0907867c7a2718051bbdc04f39e758d8c09e628930efc62386e399"
    assert np.loadtxt(p,delimiter=",").shape==(471,4)


def test_right_hand_rule_pole_positions():
    r=pf.plot("stereonet",[0,90],[90,90],show_poles=True)
    points=np.asarray(r.axes[0].collections[-1].get_offsets())
    np.testing.assert_allclose(points,[[-1.,0.],[0.,1.]],atol=1e-8)
    plt.close(r.figures[0])


def test_nyquist_sign_and_independent_fit():
    r=pf.plot("nyquist", [[1,-2],[2,-3]], fit=[1-1j,2-2j,3+0j])
    np.testing.assert_allclose(r.axes[0].collections[-1].get_offsets(), [[1,2],[2,3]])
    plt.close(r.figures[0])


@pytest.mark.parametrize("name,args,kwargs,key",[
    ("chromaticity",([.9],[.5]),{},"x"),
    ("harris",(["a","b"],["b","a"]),{},"younger"),
    ("geochemical_spider",(["Fe","Mn"],[[1,0]],[1,2]),{},"values"),
    ("classification",([1],[2],{"A":[[0,0],[1,1],[2,2]]},"test"),{},"regions"),
    ("stereonet",([0],[91]),{},"dip"),
    ("ipf_key",([0,1,0],[0,0,1],["red"],"test"),dict(triangles=[[0,1,9]]),"triangles"),
    ("crystal_cell",(np.eye(3),[[1,0,0]],["A"]),{},"fractional"),
    ("crystal_morphology",([[0,0,0],[1,0,0],[0,1,0]],[[0,1,2]]),dict(substrate_z=1),"substrate_z"),
    ("nyquist",([1-1j,2-.2j],),dict(frequency=[0,1]),"frequency"),
])
def test_actionable_preflight(name,args,kwargs,key):
    report=pf.diagnose(name,*args,**kwargs)
    assert not report["ok"]
    assert key in report["error"]["parameter"],report
