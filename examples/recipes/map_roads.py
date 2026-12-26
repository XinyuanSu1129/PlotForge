"""交通图 道路线方向箭头及 Shapefile。运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import matplotlib

matplotlib.use("Agg")
import geopandas as gpd

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf
from plotforge.plotforge_maps import ROOT


roads = gpd.read_file(ROOT / "roads.geojson").explode(ignore_index=True)
major = roads[roads["type"] == "Major Highway"]
route = major.loc[[major.to_crs(3310).length.idxmax()]]
folder = TemporaryDirectory()
route.to_file(Path(folder.name) / "route.shp")
layers = [
    dict(source="states.geojson", kind="admin", color="#f2f0e8", line_color="#80766b"),
    dict(source=roads, kind="transport", line_color="#c1b3a5", line_width=0.65),
    dict(source=major, kind="transport", line_color="#886f58", line_width=1.15),
    dict(source=Path(folder.name) / "route.shp", kind="route", arrow=True, line_color="#c53e24", line_width=2.2),
    dict(source="cities.csv", label="name", font_size=8, color="#1a394b", point_area=17),
]
options = dict(
    map_path=ROOT,
    layers=layers,
    lon_range=(-123.6, -118.25),
    lat_range=(36.7, 40.85),
    target_crs="EPSG:3857",
    map_width=8,
    scale_bar=True,
    north_arrow=True,
)
cfg = pf.settings(
    canvas={"size": (8.8, 7.6), "gradient": None}, title="Highways  /  California and Nevada", export={"dpi": 160}
)
pf.validate("map", config=cfg, **options)
result = pf.plot("map", config=cfg, **options)
result.axes[0].text(
    0.5,
    -0.045,
    "Natural Earth 1:10m   |   Arrow shows digitizing order, not traffic flow",
    ha="center",
    transform=result.axes[0].transAxes,
    fontsize=9,
    color="#425367",
)
print(result.check_quality()["issues"])
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
folder.cleanup()
