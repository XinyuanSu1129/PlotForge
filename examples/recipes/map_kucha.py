"""龟兹石窟地质与绿洲图 · 克孜尔、库木吐喇、克孜尔尕哈、森木塞姆。资源目录由 PLOTFORGE_KUCHA_MAPS 指向 public/maps。"""

import os
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
import rasterio as rio
from matplotlib import font_manager, patheffects, colors
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
from scipy.ndimage import gaussian_filter

here = Path(__file__).resolve().parent
if here.name == "recipes":
    sys.path.insert(0, str(here.parents[2]))
import plotforge as pf

# Local study: the data are intentionally not shipped in PlotForge.
# Accept a user-provided directory, or a local (gitignored) maps link.
root = Path(os.getenv("PLOTFORGE_KUCHA_MAPS", str(here / "maps"))).expanduser()
data = root / "kucha"
required = [
    root / "xinjiang_prefectures_650000_datav.geojson",
    *[data / name for name in ("sites.csv", "geology.geojson", "osm_sites.geojson",
                               "osm_paths.geojson", "dem_30m.tif", "worldcover_10m.tif")],
]
missing = [str(f.relative_to(root)) for f in required if not f.is_file()]
if missing:
    raise FileNotFoundError(
        "map_kucha: PLOTFORGE_KUCHA_MAPS 需要包含下列外部研究资源；"
        f"实际目录={root}；缺少={missing}；请设置 PLOTFORGE_KUCHA_MAPS，"
        "或运行无需额外数据的 examples/recipes/map_study_area.py。"
        "不要使用随机或示意地理数据替代真实遗址资料。"
    )
out = Path(os.getenv("KUCHA_OUT", here.parent / "images" if here.name == "recipes" else here))
crs = "EPSG:32644"
ink = "#1b343a"
cinnabar = "#a8331d"
paper = "#faf8f1"
water = "#1688b2"
palette = {"N": "#dfab7a", "NQ": "#e5c593", "Q": "#efdfb9"}
green = {
    10: "#196d51",
    20: "#779e60",
    30: "#86ac57",
    40: "#44934c",
    80: water,
    90: "#419990",
}
fonts = font_manager.get_font_names()
font = next(
    f
    for f in (
        "Hiragino Sans GB",
        "PingFang SC",
        "Microsoft YaHei",
        "Noto Sans CJK SC",
        "SimHei",
        "Arial Unicode MS",
    )
    if f in fonts
)
halo = [patheffects.withStroke(linewidth=3.5, foreground=paper)]
geo = gpd.read_file(data / "geology.geojson").to_crs(crs)
points = pd.read_csv(data / "sites.csv")
sites = gpd.read_file(data / "osm_sites.geojson").to_crs(crs)
roads = gpd.read_file(data / "osm_paths.geojson").to_crs(crs)
project = Transformer.from_crs(4326, crs, always_xy=True)


def surface(ax, cols, detail=False):
    """在统一米制网格上计算地形晕渲，土地覆盖和地质类别采用离散值。"""
    left, right = ax.get_xlim()
    bottom, top = ax.get_ylim()
    rows = round(cols * (top - bottom) / (right - left))
    tr = rio.transform.from_bounds(left, bottom, right, top, cols, rows)

    def read(name, method, dtype):
        grid = np.empty((rows, cols), dtype=dtype)
        with rio.open(data / name) as src:
            reproject(
                rio.band(src, 1), grid, dst_crs=crs, dst_transform=tr, resampling=method
            )
        return grid

    z = read("dem_30m.tif", Resampling.cubic, "float32")
    assert z.min() > 0
    land = read("worldcover_10m.tif", Resampling.nearest, "uint8")
    dy, dx = np.gradient(z, tr.a)
    exaggeration = 1.35 if detail else 2.1
    dx *= exaggeration
    dy *= exaggeration
    intensity = (0.72 + 0.49 * (dx + dy)) / np.sqrt(1 + dx * dx + dy * dy)
    shade = np.clip(0.99 + (intensity - 0.72) * 0.84, 0.45, 1.28)
    if detail:
        rgb = np.full((rows, cols, 3), [239, 226, 199], dtype="uint8")
    else:
        codes = rasterize(
            ((g, i) for i, g in enumerate(geo.geometry, 1)),
            out_shape=z.shape,
            transform=tr,
            dtype="uint8",
        )
        rgb = np.uint8(
            255
            * np.array(
                [colors.to_rgb(paper)] + [colors.to_rgb(palette[c]) for c in geo.GLG]
            )
        )[codes]
    for k, c in green.items():
        mask = land == k
        if detail and mask.any():
            # 以约半个覆盖像元平滑分级色块边缘，独立的矢量图斑不参与平滑。
            mask = gaussian_filter(mask.astype("float32"), 4.5) > 0.5
        rgb[mask] = np.array(colors.to_rgb(c)) * 255
    shade[land == 80] = 1

    for i in range(3):
        rgb[:, :, i] = np.clip(rgb[:, :, i] * shade, 0, 255)
    ax.imshow(
        rgb,
        extent=(left, right, bottom, top),
        interpolation="antialiased",
        origin="upper",
        zorder=0,
    )
    if detail:
        # 等高线为 DEM 插值结果，不能据此推断洞窟边界。
        h = gaussian_filter(z, 1)
        levels = np.arange(np.ceil(h.min() / 10) * 10, h.max(), 10)
        if len(levels):
            ax.contour(
                left + (np.arange(cols) + 0.5) * tr.a,
                top - (np.arange(rows) + 0.5) * tr.a,
                h,
                levels=levels,
                colors="#755130",
                linewidths=0.55,
                alpha=0.64,
                zorder=1,
            )


def main():
    cfg = pf.settings(
        canvas=dict(size=(16, 15.65), face=paper, gradient=None),
        export=dict(dpi=320, tight=False),
    )
    layers = [
        dict(
            source="geology.geojson",
            kind="geology",
            color="none",
            line_color="#6d5139",
            line_width=0.62,
            alpha=0.78,
        ),
        dict(
            source="faults.geojson",
            kind="geology",
            line_color="#932848",
            line_width=1.35,
            line_style="--",
        ),
        dict(
            source="sites.csv",
            kind="site",
            color=cinnabar,
            point_area=180,
            line_color="white",
            line_width=1.5,
        ),
    ]
    r = pf.plot(
        "map",
        map_path=data,
        layers=layers,
        target_crs=crs,
        lon_range=(82.22, 83.34),
        lat_range=(41.53, 41.925),
        config=cfg,
        scale_bar=True,
        north_arrow=True,
    )
    fig = r.figure
    ax = r.axes[0]

    def text(x, y, s, size=11, c=ink, **kw):
        kw.setdefault("weight", 300)
        return fig.text(
            x, y, s, fontsize=size, color=c, fontfamily=font, va="center", **kw
        )

    def rule(y):
        fig.add_artist(
            Line2D(
                [0.035, 0.965],
                [y, y],
                transform=fig.transFigure,
                lw=0.8,
                color="#b6b7a8",
            )
        )

    def frame(view):
        view.set_xticks([])
        view.set_yticks([])
        for spine in view.spines.values():
            spine.set(color="#655f4e", linewidth=0.65)

    w = 0.93
    h = w * 16 / 15.65 * np.ptp(ax.get_ylim()) / np.ptp(ax.get_xlim())
    ax.set_position([0.035, 0.891 - h, w, h])
    frame(ax)
    surface(ax, 4600)
    # 经纬度刻度通过投影与图框求交定位。
    from scipy.optimize import brentq

    west, east = ax.get_xlim()
    south, north = ax.get_ylim()
    for lon in np.arange(82.3, 83.34, 0.2):
        lat = brentq(lambda v: project.transform(lon, v)[1] - north, 41, 42.2)
        x = project.transform(lon, lat)[0]
        ax.plot([x, x], [north, north - 550], lw=0.9, color=ink, zorder=9)
        ax.annotate(
            f"{lon:.1f}°E",
            (x, north),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            size=9,
            color=ink,
            annotation_clip=False,
        )
    for lat in np.arange(41.6, 41.925, 0.1):
        lon = brentq(lambda v: project.transform(v, lat)[0] - west, 82, 84)
        y = project.transform(lon, lat)[1]
        ax.plot([west, west + 550], [y, y], lw=0.9, color=ink, zorder=9)
        ax.annotate(
            f"{lat:.1f}°N",
            (west, y),
            xytext=(-5, 0),
            textcoords="offset points",
            rotation=90,
            ha="right",
            va="center",
            size=9,
            color=ink,
            annotation_clip=False,
        )
    text(0.035, 0.968, "龟兹石窟地质与绿洲分布图", 27, weight=600)
    text(
        0.036,
        0.924,
        "天山南麓   /   新疆拜城至库车一带      ·      地层年代、断裂与现代地表覆盖",
        13,
        "#4c6466",
    )
    loc = fig.add_axes([0.79, 0.915, 0.18, 0.077])
    province = gpd.read_file(root / "xinjiang_prefectures_650000_datav.geojson")
    province.plot(
        ax=loc, color="#e2d5b9", edgecolor="#96886e", linewidth=0.34, aspect=1.35
    )
    loc.scatter([82.78], [41.73], s=55, c=cinnabar, edgecolors="white", zorder=4)
    loc.set_axis_off()
    text(0.761, 0.952, "新疆", 11)
    text(0.761, 0.932, "区位", 10)
    for i, p in points.iterrows():
        xy = project.transform(p.lon, p.lat)
        ax.annotate(
            "ABCD"[i],
            xy,
            ha="center",
            va="center",
            size=9,
            color="white",
            weight="bold",
            zorder=11,
        )
        dx, dy = [(-13, 15), (14, 11), (15, 10), (-14, 14)][i]
        ax.annotate(
            p["name"] + "石窟",
            xy,
            xytext=(dx, dy),
            textcoords="offset points",
            ha="left" if dx > 0 else "right",
            va="center",
            fontfamily=font,
            fontsize=13.5,
            weight=600,
            color=ink,
            path_effects=halo,
            zorder=10,
        )

    def place(x, y, label, col, rotation=0):
        ax.text(
            *project.transform(x, y),
            label,
            color=col,
            fontsize=12,
            fontfamily=font,
            weight=300,
            rotation=rotation,
            ha="center",
            va="center",
            path_effects=halo,
            zorder=8,
        )

    place(82.40, 41.746, "克孜尔水库", "#145b77", 0)
    place(82.676, 41.678, "渭 干 河", "#145b77", -65)
    place(83.16, 41.729, "牙哈隐伏断裂", "#862444", 12)
    y = 0.891 - h - 0.022
    for x, c, label in [
        (0.035, palette["N"], "新近系 N"),
        (0.16, palette["NQ"], "新近系—第四系 NQ"),
        (0.355, palette["Q"], "第四系 Q"),
        (0.478, green[40], "农田及其他植被"),
        (0.658, water, "水体"),
        (0.753, "#932848", "断裂（含隐伏）"),
    ]:
        if x > 0.75:
            fig.add_artist(
                Line2D(
                    [x, x + 0.025],
                    [y, y],
                    transform=fig.transFigure,
                    lw=1.6,
                    ls="--",
                    color=c,
                )
            )
        else:
            fig.add_artist(
                Rectangle(
                    (x, y - 0.006),
                    0.021,
                    0.012,
                    transform=fig.transFigure,
                    fc=c,
                    ec="#766d58",
                    lw=0.35,
                )
            )
        text(x + 0.031, y, label, 10.8)
    rule(y - 0.021)
    text(0.035, y - 0.046, "石窟局部图斑", 16, weight=600)
    text(
        0.188,
        y - 0.046,
        "三幅同尺度，北向上   /   红线为 OpenStreetMap 标绘面，面积仅指该图斑，不代表窟群总占地或保护范围。",
        11,
    )
    panelw = 0.298
    panelh = panelw * 16 / 15.65 * 400 / 650
    for i, row in sites.iterrows():
        x = 0.035 + i * 0.316
        view = fig.add_axes([x, y - 0.071 - panelh, panelw, panelh])
        x0, y0, x1, y1 = row.geometry.bounds
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        view.set(xlim=(cx - 325, cx + 325), ylim=(cy - 200, cy + 200), aspect="equal")
        view.set_autoscale_on(False)
        surface(view, 740, True)
        roads.plot(ax=view, color="#fffdfa", linewidth=1.45, zorder=2, aspect=None)
        sites.iloc[[i]].plot(
            ax=view,
            facecolor="#bc321f40",
            edgecolor=cinnabar,
            linewidth=2.1,
            zorder=4,
            aspect=None,
        )
        view.set(xlabel="", ylabel="")
        frame(view)
        view.plot(
            [cx - 295, cx - 195],
            [cy - 168] * 2,
            color=ink,
            lw=2,
            marker="|",
            path_effects=halo,
            zorder=6,
        )
        view.text(
            cx - 245,
            cy - 153,
            "100 m",
            ha="center",
            size=9,
            color=ink,
            path_effects=halo,
            zorder=6,
        )
        yy = y - 0.092 - panelh
        text(x, yy, "ABC"[i] + "   " + row["name"] + "石窟", 13, weight=600)
        text(
            x + panelw,
            yy,
            f"约 {row.area_m2:,.0f} 平方米",
            13,
            cinnabar,
            ha="right",
            weight=600,
        )
    text(
        0.035,
        yy - 0.032,
        "克孜尔世界遗产区为 1,798.48 公顷（UNESCO 1442-025）。森木塞姆石窟分布直径约 800 米，缺少可靠面界，仅标位置。",
        10.8,
    )
    rule(yy - 0.054)
    text(
        0.035,
        yy - 0.07,
        "地质  USGS geo3al 1:500 万、CAFD 2023    /    地形  Copernicus DEM GLO-30    /    地表覆盖  ESA WorldCover 2021（10 m）",
        9.3,
    )
    text(
        0.035,
        yy - 0.087,
        "© OpenStreetMap contributors  ·  Wikidata  ·  阿里云 DataV    /    WGS 84  UTM 44N    /    详图棕线为 10 m 等高线，白线为道路。",
        9.3,
    )
    fig.text(
        0.035,
        yy - 0.108,
        "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium",
        fontsize=8,
        color=ink,
    )
    fig.text(
        0.035,
        yy - 0.122,
        "Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA, all rights reserved.",
        fontsize=8,
        color=ink,
    )
    print(r.check_quality()["issues"])
    print(r.save(out / "map_kucha.png"))
    prints = out.parent / "prints" if out == here.parent / "images" else out
    print(r.save(prints / "map_kucha.pdf"))


if __name__ == "__main__":
    main()
