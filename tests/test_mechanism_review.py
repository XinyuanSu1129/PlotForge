"""Actual pixel review and lightweight vector mechanisms."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from plotforge import Drawing, review_image, compare_images, check_quality
from plotforge.drawing.mechanism import shaded_sphere, filament, curved_flow


def test_review_preserves_native_rgba_crops_and_source(tmp_path):
    array=np.arange(73*101*4,dtype=np.uint32).reshape(73,101,4).astype(np.uint8)
    path=tmp_path/"source.png"
    Image.fromarray(array,"RGBA").save(path)
    original=path.read_bytes()
    report=review_image(path,tmp_path/"review",regions={"反应边界":(13,17,43,52)},
                        units="pixel",overview_max_px=160,sheet_tile_px=160)
    assert path.read_bytes()==original
    assert report["source"]["sha256"]==hashlib.sha256(original).hexdigest()
    assert report["regions"][0]["bbox_px"]==[13,17,43,52]
    assert report["automatic_verdict"] is None
    with Image.open(report["regions"][0]["path"]) as crop:
        assert crop.size == (30,35)
        assert crop.mode == "RGBA"
        assert np.array_equal(np.asanyarray(crop),array[17:52,13:43])
    for f in ("overview.png","locations.png","contact_sheet.png","review.json"):
        assert (tmp_path/"review"/f).is_file()
    assert json.loads((tmp_path/"review"/"review.json").read_text())["regions"][0]["name"] == "反应边界"


def test_review_fraction_rounding_grid_and_source_collision(tmp_path):
    path=tmp_path/"overview.png"
    Image.new("RGB",(331,212),"white").save(path)
    before=path.read_bytes()
    with pytest.raises(ValueError,match="覆盖 source"):
        review_image(path,tmp_path)
    r=review_image(path,tmp_path/"grid",regions={"corner":(.1,.25,.8,.9)},sheet_tile_px=128)
    assert r["regions"][0]["bbox_px"] == [33,53,265,191]
    g=review_image(path,tmp_path/"small",grid=(3,2),crop_size=600,sheet_tile_px=128)
    assert len(g["regions"])==1
    assert g["regions"][0]["bbox_px"]==[0,0,331,212]
    assert path.read_bytes()==before


def test_review_feedback_failures_and_explicit_overwrite(tmp_path):
    path=tmp_path/"a.png"
    Image.new("L",(55,40),12).save(path)
    with pytest.raises(ValueError,match="regions"):
        review_image(path,tmp_path/"bad",regions={"x":(.5,0,.1,1)})
    with pytest.raises(ValueError,match="max_pixels"):
        review_image(path,tmp_path/"bad",max_pixels=100)
    with pytest.raises(ValueError,match="grid"):
        review_image(path,tmp_path/"bad",grid=(10,10))
    with pytest.raises(ValueError,match="units"):
        review_image(path,tmp_path/"bad",units="cm")
    out=tmp_path/"fixed"
    review_image(path,out,sheet_tile_px=128)
    with pytest.raises(FileExistsError):
        review_image(path,out,sheet_tile_px=128)
    assert review_image(path,out,sheet_tile_px=128,overwrite=True)["source"]["size_px"]==[55,40]


def test_compare_image_fractional_locations_different_sizes(tmp_path):
    a,b=tmp_path/"a.png",tmp_path/"b.png"
    Image.new("RGB",(100,80),"#335577").save(a)
    Image.new("RGB",(200,160),"#662211").save(b)
    r=compare_images(a,b,tmp_path/"compare",regions={"top":(.1,.25,.5,.75)},
                     overview_max_px=256,sheet_tile_px=150)
    assert r["before"]["regions"][0]["bbox_px"]==[10,20,50,60]
    assert r["after"]["regions"][0]["bbox_px"]==[20,40,100,120]
    assert r["automatic_verdict"] is None
    assert Path(r["comparison"]).exists()
    with Image.open(r["after"]["regions"][0]["path"]) as im:
        assert im.size==(80,80)
        assert im.getpixel((0,0))==(102,34,17)


def test_sphere_alpha_does_not_accumulate_toward_center(tmp_path):
    d=Drawing(250,120,face="white")
    shaded_sphere(d,(60,60),32,color="#6aa4c2",steps=30,alpha=.4)
    with d.group("parts",origin=(120,0)):
        shaded_sphere(d,(55,60),25,color="#ae634e",steps=24)
    path=d.save(tmp_path/"spheres.png",dpi=200,transparent=True)
    with Image.open(path) as im:
        assert im.mode=="RGBA"
        arr=np.asanyarray(im)
        scale=im.width/250
        center=arr[round(60*scale),round(60*scale),3]
        mid=arr[round(60*scale),round(73*scale),3]
        # One alpha surface, not a stack of semitransparent rings.
        assert 85<=int(center)<=120
        assert 75<=int(mid)<=125
        assert arr[round(60*scale),round(175*scale),3]>=245
    assert len(d.groups["parts"])>=24
    assert Path(d.save(tmp_path/"spheres.svg")).exists()


def test_filament_and_flow_transform_and_validation(tmp_path):
    d=Drawing(500,250)
    pts=[(0,0),(20,40),(65,-25),(100,20)]
    with d.group("network",origin=(120,125)):
        strand=filament(d,pts,line_width=5)
        arrow=curved_flow(d,pts,line_width=1.5)
    assert len(strand)==3
    assert arrow in d.groups["network"]
    assert np.allclose(arrow.get_transform().transform((0,0)),d.ax.transData.transform((120,125)))
    assert check_quality(d)["ok"]
    assert Path(d.save(tmp_path/"net.svg")).exists()
    for f in (filament,curved_flow):
        with pytest.raises(ValueError,match="points"):
            f(d,[(0,0),(1,2)])
        with pytest.raises(ValueError,match="line_width"):
            f(d,pts,line_width=-1)
    with pytest.raises(ValueError,match="highlight"):
        shaded_sphere(d,(100,100),10,highlight=(1,1))
    with pytest.raises(ValueError,match="radius"):
        shaded_sphere(d,(100,100),-10)
