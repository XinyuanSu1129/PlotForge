"""分级设色图 GeoPackage 与地震计数。运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import matplotlib

matplotlib.use("Agg")
import geopandas as gpd
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf
from plotforge.plotforge_maps import ROOT


from shapely.geometry import box

events = pd.read_csv(ROOT / "earthquakes.csv")
edges_x = np.arange(-123.5, -118, 0.5)
edges_y = np.arange(37, 41, 0.5)
counts = np.histogram2d(events.lon, events.lat, bins=(edges_x, edges_y))[0]
cells = [box(x, y, x + 0.5, y + 0.5) for x in edges_x[:-1] for y in edges_y[:-1]]
frame = gpd.GeoDataFrame(dict(events=counts.ravel()), geometry=cells, crs=4326)
folder = TemporaryDirectory()
gpkg = Path(folder.name) / "counts.gpkg"
frame.to_crs(3310).to_file(gpkg, layer="cells")
layers = [
    dict(
        source=gpkg,
        layer="cells",
        column="events",
        bins=[0, 1, 5, 10, 50, 100, 1000],
        colormap="YlOrRd",
        colorbar_label="Event count",
        line_color="white",
    ),
    dict(source="states.geojson", kind="admin", color="none", line_color="#394454", line_width=1.2),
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
    canvas={"size": (8.8, 7.6), "gradient": None}, title="Epicentres per 0.5° cell", export={"dpi": 160}
)
pf.validate("map", config=cfg, **options)
result = pf.plot("map", config=cfg, **options)
result.axes[0].text(
    0.5,
    -0.045,
    "USGS monthly feed   |   26 Nov – 26 Dec 2026 UTC • complete cells only",
    ha="center",
    transform=result.axes[0].transAxes,
    fontsize=9,
    color="#425367",
)
print(result.check_quality()["issues"])
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
folder.cleanup()
