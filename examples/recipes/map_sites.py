"""遗址与矿源 Excel 点位及路线示意。运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import matplotlib

matplotlib.use("Agg")
import pandas as pd

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf
from plotforge.plotforge_maps import ROOT


sites = pd.DataFrame({"经度": [-122.1, -121.98, -121.1], "纬度": [38.2, 38.28, 39.1], "id": ["A", "B", "C"]})
mines = pd.DataFrame({"lon": [-120.5, -120.9], "lat": [38.4, 38.6], "id": ["M1", "M2"]})
folder = TemporaryDirectory()
excel = Path(folder.name) / "sites.xlsx"
sites.to_excel(excel, index=False)
layers = [
    dict(source="states.geojson", kind="admin", color="#efece3", line_color="#847d71"),
    dict(source=excel, kind="route", arrow=True, line_style="--", line_color="#665950"),
    dict(source=excel, kind="site", label="id", point_area=55),
    dict(source=mines, kind="mineral", label="id", marker="D", point_area=60),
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
    clip=[(-123, 37.4), (-119.9, 37.5), (-120.4, 40), (-122.8, 39.8)],
)
cfg = pf.settings(
    canvas={"size": (8.8, 7.6), "gradient": None}, title="Synthetic sites and mineral sources", export={"dpi": 160}
)
pf.validate("map", config=cfg, **options)
result = pf.plot("map", config=cfg, **options)
result.axes[0].text(
    0.5,
    -0.045,
    "Illustrative points and route only • no archaeological claims   |   Natural Earth",
    ha="center",
    transform=result.axes[0].transAxes,
    fontsize=9,
    color="#425367",
)
print(result.check_quality()["issues"])
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
folder.cleanup()
