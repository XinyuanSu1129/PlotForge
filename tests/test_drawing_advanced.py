"""回归测试：自由绘图新组件的坐标变换、公式与输入边界。"""
import numpy as np
import pytest
from plotforge import Drawing
from plotforge.drawing import Anchor, Connection


def test_named_anchors_nested_transform_and_live_wire():
    d=Drawing(500,350)
    with d.group("parent",origin=(28,34)):
        ports=d.anchored_node("a",(100,90),"a",width=80,height=40,ports={"sensor":(30,12)})
    d.anchored_node("b",(320,190),"b",width=80,height=40)
    cn=d.connect("a.east","b.west")
    assert isinstance(ports["sensor"],Anchor) and isinstance(cn,Connection)
    np.testing.assert_allclose(d.anchor_point("a.east"),(168,124))
    d.transform_group("a",dx=20,angle=90)
    np.testing.assert_allclose(d.anchor_point("a.east"),(148,164),atol=1e-8)
    np.testing.assert_allclose(cn.path[0],d.anchor_point("a.east"))
    d.transform_group("parent",dy=15)
    np.testing.assert_allclose(cn.path[0],(148,179),atol=1e-8)
    wire=d.connect("a.sensor","b.west",route="orthogonal",arrow=False)
    assert len(wire.artist.get_xdata())==4
    with pytest.raises(ValueError,match="不存在"):d.connect("bad","b.east")
    with pytest.raises(ValueError,match="重名|已存在|唯一"):d.anchored_node("a",(0,0),"dup")
    with pytest.raises(ValueError,match="orthogonal"):d.connect("a.east","b.west",route="orthogonal")


def test_radial_dimension_ratio():
    d=Drawing(300,250)
    _,r=d.radial_dimension((120,100),60,unit="µm",units_per_value=2)
    _,diam=d.radial_dimension((120,100),60,kind="diameter",unit="µm",units_per_value=2)
    assert r.get_text()=="R30 µm"
    assert diam.get_text()=="Ø60 µm"
    with pytest.raises(ValueError,match="radius"):d.radial_dimension((100,100),0)


def test_thin_lens_real_virtual_parallel():
    d=Drawing(1000,600)
    for u,v,m in [(150,75,-.5),(25,-50,2)]:
        r=d.thin_lens((400,300),focal_length=50,object_distance=u,object_height=15)
        assert r["image_distance"]==pytest.approx(v)
        assert r["magnification"]==pytest.approx(m)
    r=d.thin_lens((400,300),focal_length=50,object_distance=50,object_height=15)
    assert r["at_infinity"] and np.isinf(r["image_distance"])
    with pytest.raises(ValueError,match="focal_length"):
        d.thin_lens((40,40),focal_length=-1,object_distance=30,object_height=10)
    with pytest.raises(ValueError,match="aperture"):
        d.thin_lens((40,40),focal_length=5,object_distance=30,object_height=10,aperture=12)


def test_dag_layers_and_cycles():
    d=Drawing(900,500)
    r=d.dag({"a":"A","b":"B","c":"C","d":"D"},[("a","c"),("b","c"),("a","d"),("c","d")])
    assert r["layers"]=={"a":0,"b":0,"c":1,"d":2}
    for a,b in [("a","c"),("c","d")]:
        assert r["positions"][a][0]<r["positions"][b][0]
    with pytest.raises(ValueError,match="环"):
        d.dag({"a":"A","b":"B"},[("a","b"),("b","a")],prefix="cycle")


def test_timing_state_and_edges():
    d=Drawing(400,350)
    r=d.timing({"A":[0,0,1,0],"BUS":["Z","X","0x2","0x2"]},times=[0,1,3,5,9],width=180,edges=[3])
    np.testing.assert_allclose(r["x_positions"],[140,160,200,240,320])
    with pytest.raises(ValueError,match="times"):
        d.timing({"A":[0,1]},times=[0,0,1])
    with pytest.raises(ValueError,match="signal"):
        d.timing({"A":[0,1],"B":[0]})
    with pytest.raises(ValueError,match="不支持"):
        d.timing({"A":[2]})


def test_circuit_ports_and_logic_gate_shapes(tmp_path):
    d=Drawing(850,650)
    for i,k in enumerate(["resistor","capacitor","inductor","source","ground","junction"]):
        d.circuit(k,(100+i*120,450),k)
    np.testing.assert_allclose(d.anchor_point("resistor.in"),(45,450))
    d.connect("resistor.out","capacitor.in",arrow=False)
    d.transform_group("capacitor",angle=90)
    np.testing.assert_allclose(d.anchor_point("capacitor.in"),(220,395),atol=1e-8)
    for i,k in enumerate(["and","or","xor","not","buffer","nand","nor","xnor"]):
        d.logic_gate(k,(80+i*100,200),k,inputs=1 if k in ("not","buffer") else 3,width=80)
    assert "xor.in3" in d._named_anchors()
    with pytest.raises(ValueError,match="inputs"):d.logic_gate("bad",(100,100),"not",inputs=2)
    path=d.save(tmp_path/"advanced.png",dpi=75)
    assert path.exists() and path.stat().st_size>1000
