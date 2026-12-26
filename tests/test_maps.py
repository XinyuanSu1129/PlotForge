"""地图回归。真实样本验证地理位置，临时文件验证格式和异常。"""

import hashlib
import io
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotforge as pf
import pytest
from plotforge import plotforge_maps as maps


def test_legacy_without_gis():
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
import sys
for name in ("rasterio","pyproj","shapely","geopandas","openpyxl"):
    sys.modules[name]=None
import numpy as np
import plotforge as pf
assert pf.line([0,1],[1,2]).figure
r=pf.plot("map",None,np.arange(6).reshape(2,3),False,(0,3),(0,2),4,1.5,False,False,False,False)
assert r.axes[0].images[0].origin=="upper"
assert "map_layer" in pf.schema("map",compact=True)
""",
        ],
        check=True,
        env=dict(os.environ, MPLBACKEND="Agg", PYTHONPATH=str(Path(__file__).resolve().parents[2])),
    )


def test_resources(tmp_path, monkeypatch):
    for name, info in maps.catalog().items():
        assert all(info[k] for k in ("crs", "source", "version", "license"))
        if not name.endswith(".zip"):
            assert hashlib.sha256(maps.resource(name).read_bytes()).hexdigest() == info["sha256"]
    payload = b"resource"
    name = "test.zip"
    monkeypatch.setattr(
        maps,
        "catalog",
        lambda: {name: dict(sha256=hashlib.sha256(payload).hexdigest(), source="https://example.org")},
    )
    monkeypatch.setattr(maps, "urlopen", lambda *a, **kw: io.BytesIO(payload))
    dest = maps.resource(name, download=True, cache=tmp_path)
    assert maps.resource(name, cache=tmp_path) == dest
    dest.write_bytes(b"broken")
    with pytest.raises(FileNotFoundError):
        maps.resource(name, cache=tmp_path)
    assert maps.resource(name, cache=tmp_path, download=True).read_bytes() == payload
    dest.write_bytes(b"broken")
    monkeypatch.setattr(maps, "urlopen", lambda *a, **kw: io.BytesIO(b"wrong"))
    with pytest.raises(ValueError, match="校验"):
        maps.resource(name, cache=tmp_path, download=True)


@pytest.fixture
def gis():
    pytest.importorskip("rasterio")
    return pytest.importorskip("geopandas", minversion="1.0")


@pytest.mark.parametrize(
    "kw",
    [
        dict(layers=[]),
        dict(layers=[{}]),
        dict(graticule=-1),
        dict(lon_range=(180, -180)),
        dict(lat_range=(1, 91)),
        dict(inset={"lon_range": (0, 1)}),
        dict(map_tif="a.tif"),
        dict(layers=[dict(source="a.csv", alpha=1.2)]),
        dict(layers=[dict(source="a.shp", bins=[2, 1], column="id")]),
        dict(layers=[dict(source=pd.DataFrame({"lon": [360], "lat": [50]}))]),
        dict(layers=[dict(source="a.csv", width=7)]),
    ],
)
def test_validation(gis, kw):
    kw.setdefault("layers", [dict(source="cities.csv")])
    with pytest.raises(ValueError):
        pf.validate("map", **kw)


REGION = dict(map_path=maps.ROOT, lon_range=(-123.6, -118.25), lat_range=(36.7, 40.85), map_width=7)


def test_projection_and_scale(gis, tmp_path):
    from pyproj import Geod, Transformer

    sf = pd.read_csv(maps.ROOT / "cities.csv").query("name=='San Francisco'")
    r = pf.plot(
        "map",
        **REGION,
        target_crs="EPSG:3857",
        scale_bar=True,
        north_arrow=True,
        layers=[dict(source="terrain.tif"), dict(source=sf, label="name")],
    )
    ax = r.axes[0]
    x, y = ax.collections[0].get_offsets()[0]
    assert abs(x + 13625400) < 2000 and abs(y - 4549000) < 3000
    assert ax.texts[-1].xy == (x, y)
    assert ax.images[0].get_array().max() > 3000
    bar = ax.lines[-1]
    a, b = ax.transLimits.inverted().transform(bar.get_xydata())
    inverse = Transformer.from_crs(3857, 4326, always_xy=True)
    distance = Geod(ellps="WGS84").inv(*inverse.transform(*a), *inverse.transform(*b))[2]
    assert distance == pytest.approx(100000, abs=0.01)
    assert not r.check_quality()["issues"]
    assert r.save(tmp_path / "mixed.pdf").stat().st_size > 5000


def test_raster_clip_and_inset(gis):
    r = pf.plot(
        "map",
        **REGION,
        layers=[dict(source="terrain.tif"), dict(source="rivers.geojson")],
        clip=[(-123, 37), (-119, 37), (-119, 40), (-123, 40)],
        inset=dict(lon_range=(-121, -120), lat_range=(38, 39)),
    )
    ax = r.axes[0]
    data = ax.images[0].get_array()
    assert data.mask[0, 0] and not data.mask[800, 800]
    assert ax.child_axes[0].images[0].get_clim() == ax.images[0].get_clim()
    assert len(ax.collections) > 0


def test_real_data_formats(gis, tmp_path):
    pytest.importorskip("openpyxl")
    roads = gis.read_file(maps.ROOT / "roads.geojson")
    roads.to_crs(3310).to_file(tmp_path / "roads.shp")
    states = gis.read_file(maps.ROOT / "states.geojson")
    states["km2"] = states.to_crs(3310).area / 1e6
    states.to_file(tmp_path / "states.gpkg", layer="states")
    pd.read_csv(maps.ROOT / "cities.csv").to_excel(tmp_path / "cities.xlsx", index=False)
    r = pf.plot(
        "map",
        **REGION,
        layers=[
            dict(
                source=tmp_path / "states.gpkg",
                layer="states",
                column="km2",
                bins=[0, 50000, 300000],
                colorbar_label="km²",
            ),
            dict(source=tmp_path / "roads.shp", line_color="brown", line_width=1.25),
            dict(source="plates.geojson", kind="geology"),
            dict(source="earthquakes.csv", column="magnitude"),
            dict(source=tmp_path / "cities.xlsx", label="name", font_size=8),
        ],
    )
    ax = r.axes[0]
    assert ax.collections[1].get_linewidths()[0] == 1.25
    assert len(ax.collections[3].get_offsets()) == 955
    assert len(r.axes) == 2
    assert not r.check_quality()["issues"]


def test_crs_guard(gis):
    df = gis.read_file(maps.ROOT / "states.geojson")
    df = df.set_crs(None, allow_override=True)
    with pytest.raises(ValueError, match="CRS"):
        pf.validate("map", layers=[dict(source=df)])
    assert pf.validate("map", layers=[dict(source=df, source_crs=4326)])
    assert pf.search("地质图")[0] == "plot_map"


@pytest.mark.parametrize("name", ["terrain", "water", "geology", "roads", "overlay", "classes", "sites"])
def test_map_gallery(gis, name, tmp_path):
    import runpy
    from shutil import copyfile

    if name == "sites":
        pytest.importorskip("openpyxl")
    example = maps.ROOT.parent / "examples" / "recipes" / f"map_{name}.py"
    dest = tmp_path / "recipes" / example.name
    dest.parent.mkdir()
    copyfile(example, dest)
    result = runpy.run_path(str(dest))["result"]
    assert not result.check_quality()["issues"]
    assert result.saved_paths[-1].stat().st_size > 10000


def test_nodata_orientation_and_reprojection(gis, tmp_path):
    import rasterio as rio

    path = tmp_path / "corners.tif"
    with rio.open(
        path,
        "w",
        driver="GTiff",
        width=2,
        height=2,
        count=1,
        dtype="int16",
        nodata=-999,
        crs=4326,
        transform=rio.transform.from_bounds(-122, 37, -120, 39, 2, 2),
    ) as ds:
        ds.write(np.array([[-999, 2], [3, 4]], dtype="int16"), 1)
    r = pf.plot(
        "map",
        layers=[dict(source=path)],
        lon_range=(-122, -120),
        lat_range=(37, 39),
        target_crs="EPSG:3857",
        north_arrow=True,
        map_width=5,
    )
    ax = r.axes[0]
    a = ax.images[0].get_array()
    assert a.mask[0, 0] and a[0, -1] == 2 and a[-1, 0] == 3 and a[-1, -1] == 4
    north = next(t for t in ax.texts if getattr(t, "arrow_patch", None) is not None)
    assert north.xy[0] == pytest.approx(0.92) and north.xy[1] > 0.83


def test_label_avoidance_and_route(gis):
    df = pd.DataFrame(dict(lon=[-121, -121, -120], lat=[38, 38, 39], name=["A", "B", "C"]))
    r = pf.plot(
        "map",
        **REGION,
        layers=[
            dict(source=df, kind="route", arrow=True),
            dict(source=df, kind="site", label="name", font_size=9),
        ],
    )
    assert {t.get_text() for t in r.axes[0].texts} == {"", "A", "B", "C"}
    assert not r.check_quality()["issues"]
