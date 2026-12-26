"""多图层综合地图与局部放大。运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import pandas as pd

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf
from plotforge.plotforge_maps import ROOT

cities = pd.read_csv(ROOT / "cities.csv").nlargest(8, "pop_max")

layers = [
    dict(source="terrain.tif", kind="terrain", colormap="gist_earth", vmin=-2600, vmax=4200, alpha=0.76),
    dict(source="states.geojson", kind="admin", color="none", line_color="#343340", line_style="--"),
    dict(source="rivers.geojson", kind="hydro", line_color="#276591", line_width=1.25),
    dict(source="lakes.geojson", kind="hydro", color="#337eac"),
    dict(source="roads.geojson", kind="transport", line_color="#924328", line_width=0.65, alpha=0.85),
    dict(
        source=cities,
        kind="site",
        label="name",
        font_size=9,
        color="#15223b",
        line_color="white",
        point_area=30,
        zorder=15,
    ),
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
    inset=dict(lon_range=(-120.35, -119.65), lat_range=(38.78, 39.45), bounds=(0.67, 0.095, 0.31, 0.32)),
)
cfg = pf.settings(
    canvas={"size": (8.8, 7.6), "gradient": None}, title="Sierra Nevada  /  Regional overview", export={"dpi": 160}
)
pf.validate("map", config=cfg, **options)
result = pf.plot("map", config=cfg, **options)
result.axes[0].text(
    0.5,
    -0.045,
    "Natural Earth • Mapzen • USGS • NOAA ETOPO1   |   Inset • Lake Tahoe",
    ha="center",
    transform=result.axes[0].transAxes,
    fontsize=9,
    color="#425367",
)
print(result.check_quality()["issues"])
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
