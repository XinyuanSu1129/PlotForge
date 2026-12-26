"""水系图与自定义区域裁剪。运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import geopandas as gpd
import pandas as pd

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf
from plotforge.plotforge_maps import ROOT

cities = pd.read_csv(ROOT / "cities.csv").nlargest(8, "pop_max")
states = gpd.read_file(ROOT / "states.geojson")
region = states[states.name == "California"]
layers = [
    dict(source="states.geojson", kind="admin", color="#ecede1", line_color="#8d927e"),
    dict(source="rivers.geojson", kind="hydro", line_color="#2675a1", line_width=1.6),
    dict(source="lakes.geojson", kind="hydro", color="#469ac4"),
    dict(source=cities, kind="site", label="name", point_area=24, font_size=9, color="#20354a"),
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
    clip=region,
)
cfg = pf.settings(
    canvas={"size": (8.8, 7.6), "gradient": None}, title="Rivers and lakes  /  California", export={"dpi": 160}
)
pf.validate("map", config=cfg, **options)
result = pf.plot("map", config=cfg, **options)
result.axes[0].text(
    0.5,
    -0.045,
    "Natural Earth 1:10m   |   Clipped to California",
    ha="center",
    transform=result.axes[0].transAxes,
    fontsize=9,
    color="#425367",
)
print(result.check_quality()["issues"])
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
