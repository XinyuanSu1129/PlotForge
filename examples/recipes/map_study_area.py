"""研究区概况图与区域定位图。真实地形、水系及城镇，运行前安装 plotforge[maps]。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regression_fit import pf
from plotforge.plotforge_maps import ROOT
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from pyproj import Transformer

# 低于零米的内陆平原保留陆地颜色，湖泊与河流由水文图层绘制。
relief = LinearSegmentedColormap.from_list("study_relief", [
    (0, "#85b499"), (.5, "#85b499"), (.54, "#c7d6a0"),
    (.63, "#f1dea5"), (.77, "#ce9865"), (.9, "#996e59"), (1, "#fffaf4"),
], N=1024)
if relief.name not in plt.colormaps():
    plt.colormaps.register(relief)
cities = pd.read_csv(ROOT / "cities.csv")
towns = cities[cities.name.isin(["Sacramento", "Stockton", "Fresno", "Carson City", "Modesto", "Reno"])]
lon, lat = (-121.95, -119.13), (36.97, 39.83)
ink, water = "#193c50", "#327cab"
cfg = pf.settings(canvas=dict(size=(10, 7.6), gradient=None), font=dict(note=10, color=ink),
                  frame=dict(grid=False, color=ink, border=.8), export=dict(dpi=320))
result = pf.plot(
    "map", config=cfg, map_path=ROOT, target_crs="EPSG:32610", map_width=10,
    lon_range=lon, lat_range=lat, north_arrow=True, scale_bar=True, graticule=1,
    layers=[
        dict(source="terrain.tif", kind="terrain", colormap=relief.name, vmin=-4200, vmax=4200),
        dict(source="states.geojson", kind="admin", color="none", line_color=ink, line_style="--"),
        dict(source="rivers.geojson", kind="hydro", line_color=water, line_width=1.05),
        dict(source="lakes.geojson", kind="hydro", color=water, line_color=water),
        dict(source=towns, kind="site", label="name", color=ink, point_area=40,
             line_color="white", font_size=10, zorder=72),
    ],
)
fig, ax = result.figure, result.axes[0]
ax.set_position([.035, .11, .54, .80])
project = Transformer.from_crs(4326, 32610, always_xy=True)
from scipy.optimize import brentq

def edge_tick(value, axis):
    # 固定图框另一维，在经纬线与图框相交处放置刻度。
    def delta(pos):
        xy = (pos, ax.get_ylim()[0]) if axis == 0 else (ax.get_xlim()[0], pos)
        return project.transform(*xy, direction="INVERSE")[axis] - value

    return brentq(delta, *(ax.get_xlim() if axis == 0 else ax.get_ylim()))

ax.set_xticks([edge_tick(x, 0) for x in (-121, -120)], ["121°W", "120°W"])
ax.set_yticks([edge_tick(y, 1) for y in (38, 39)], ["38°N", "39°N"])
ax.tick_params(top=False, right=False)
with plt.rc_context({"font.family": ax.title.get_fontfamily()}):
    fig.text(.06, .945, "A   内华达山脉中段与中央谷地", fontsize=16, color=ink)
    fig.text(.63, .945, "B   研究区位置", fontsize=14, color=ink)
    locator = fig.add_axes([.63, .53, .32, .38], facecolor="#deedf2")
    states = gpd.read_file(ROOT / "states.geojson")
    states.plot(ax=locator, facecolor="#f1e8ce", edgecolor="#807e6c", linewidth=1)
    # 将投影图框四个角反算到定位图，避免直接用经纬度外包矩形。
    west, east = ax.get_xlim()
    south, north = ax.get_ylim()
    outline = project.transform([west, east, east, west], [south, south, north, north], direction="INVERSE")
    locator.fill(*outline, edgecolor="#b52f24", facecolor="#bf523322", linewidth=2)
    locator.set(xlabel="", ylabel="", xlim=(-123.6, -118.25), ylim=(36.7, 40.85), xticks=[], yticks=[], aspect=1.28)
    locator.text(-123.2, 40.2, "California", fontsize=10, color=ink)
    locator.text(-119.8, 40.2, "Nevada", fontsize=10, color=ink)
    fig.text(.63, .465, "高程（m）", fontsize=12, color=ink)
    bar = fig.colorbar(ax.images[0], cax=fig.add_axes([.63, .415, .32, .025]), orientation="horizontal",
                       ticks=[0, 1000, 2000, 3000, 4000])
    bar.ax.set_xlim(0, 4200)
    fig.legend(handles=[Line2D([], [], marker="o", linestyle="", color=ink, label="城镇"),
                        Line2D([], [], color=water, lw=2, label="河湖"),
                        Line2D([], [], color=ink, ls="--", label="州界"),
                        Rectangle((0, 0), 1, 1, ec="#b52f24", fc="none", label="研究范围")],
               bbox_to_anchor=(.62, .345), loc="upper left", ncol=2, frameon=False, fontsize=11)

credits = "WGS 84 / UTM 10N · Natural Earth · Mapzen Terrarium z6 · USGS · NOAA ETOPO1"
path = Path(__file__).resolve()
print(result.check_quality()["issues"])
print(result.save(path.parents[1] / "images" / f"{path.stem}.png", metadata={"Description": credits}))
