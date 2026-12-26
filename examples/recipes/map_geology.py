"""地质图 板块边界模型与地震震中。运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path
import matplotlib

matplotlib.use("Agg")

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf
from plotforge.plotforge_maps import ROOT


layers = [
    dict(source="states.geojson", kind="admin", color="#f1eee7", line_color="#86827c"),
    dict(source="plates.geojson", kind="geology", line_color="#bb4935", line_style="--", line_width=2),
    dict(
        source="earthquakes.csv",
        kind="geology",
        column="magnitude",
        colormap="viridis",
        point_area=12,
        alpha=0.78,
        colorbar_label="Reported magnitude",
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
    graticule=1,
)
cfg = pf.settings(
    canvas={"size": (8.8, 7.6), "gradient": None},
    title="Epicentres  /  26 Nov – 26 Dec 2026 UTC",
    export={"dpi": 160},
)
pf.validate("map", config=cfg, **options)
result = pf.plot("map", config=cfg, **options)
result.axes[0].text(
    0.5,
    -0.045,
    "USGS monthly feed   |   Red line • PB2002 plate model, Bird / Nordpil, ODC-By",
    ha="center",
    transform=result.axes[0].transAxes,
    fontsize=9,
    color="#425367",
)
print(result.check_quality()["issues"])
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
