"""地形图与测地比例尺。运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path
import matplotlib

matplotlib.use("Agg")

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf
from plotforge.plotforge_maps import ROOT


layers = [
    dict(
        source="terrain.tif",
        kind="terrain",
        colormap="terrain",
        vmin=-3800,
        vmax=4000,
        colorbar_label="Elevation (m)",
    ),
    dict(source="states.geojson", kind="admin", color="none", line_color="#303a4e", line_width=0.8),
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
    show_coordinates=True,
)
cfg = pf.settings(
    canvas={"size": (8.8, 7.6), "gradient": None}, title="Relief  /  California and Nevada", export={"dpi": 160}
)
pf.validate("map", config=cfg, **options)
result = pf.plot("map", config=cfg, **options)
credits = "Mapzen • USGS • NOAA ETOPO1   |   Terrarium z6"
print(result.check_quality()["issues"])
path = here.parent / "images" / (Path(__file__).stem + ".png")
print(result.save(path, metadata={"Description": credits}))
