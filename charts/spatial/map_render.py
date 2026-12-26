"""按投影视口绘制栅格、矢量、标注与地图装饰。仅在 layers 模式加载。"""

from pathlib import Path

import numpy as np
from matplotlib import colors, patheffects
from matplotlib import pyplot as plt
from matplotlib.transforms import Bbox
from pyproj import CRS, Geod, Transformer

from .map_inputs import load


def raster(ax, path, s, mask, bounds):
    """在目标网格上按需采样，保留 NoData、透明通道及裁剪孔洞。"""
    import rasterio as rio
    from rasterio.features import geometry_mask
    from rasterio.vrt import WarpedVRT

    left, bottom, right, top = bounds
    ratio = (right - left) / (top - bottom)
    width, height = max(1, round(1600 * min(1, ratio))), max(1, round(1600 * min(1, 1 / ratio)))
    transform = rio.transform.from_bounds(*bounds, width, height)
    with rio.open(path) as ds:
        if not ds.crs and not s.get("source_crs"):
            raise ValueError(f"{path} 缺少 CRS，请指定 source_crs")
        if ds.crs and "source_crs" in s and ds.crs != CRS(s["source_crs"]):
            raise ValueError("source_crs 与 GeoTIFF 不符")
        rgb = ds.count >= 3
        options = dict(
            src_crs=ds.crs or s.get("source_crs"),
            crs=s["crs"],
            transform=transform,
            width=width,
            height=height,
            add_alpha=rio.enums.ColorInterp.alpha not in ds.colorinterp,
        )
        with WarpedVRT(ds, **options) as vrt:
            data = vrt.read([1, 2, 3] if rgb else [1])
            opacity = (
                vrt.read(vrt.colorinterp.index(rio.enums.ColorInterp.alpha) + 1)
                if rio.enums.ColorInterp.alpha in vrt.colorinterp
                else vrt.dataset_mask()
            )
            valid = opacity > 0
            valid &= np.isfinite(data).all(axis=0)
        if mask is not None:
            valid &= geometry_mask([mask], (height, width), transform, invert=True)
        params = dict(
            extent=(left, right, bottom, top),
            origin="upper",
            interpolation="nearest",
            alpha=s.get("alpha", 1),
            zorder=s["zorder"],
        )
        if rgb:
            if "colorbar_label" in s:
                raise ValueError("RGB 底图无标量色标")
            rgba = np.dstack(
                [np.clip(data.transpose(1, 2, 0), 0, 255), np.where(valid, opacity, 0).clip(0, 255)]
            ).astype("uint8")
            return ax.imshow(rgba, **params)
        try:
            palette = ds.colormap(1)
        except ValueError:
            palette = None
        if palette and "colormap" not in s:
            lut = np.zeros((max(palette) + 1, 4), dtype="uint8")
            for i, v in palette.items():
                lut[i] = v
            rgba = lut[data[0]]
            rgba[~valid] = 0
            return ax.imshow(rgba, **params)
        return ax.imshow(
            np.ma.array(data[0], mask=~valid),
            cmap=s.get("colormap", "terrain"),
            vmin=s.get("vmin"),
            vmax=s.get("vmax"),
            **params,
        )


def features(ax, frame, s, labels):
    point = frame.geom_type.isin(["Point", "MultiPoint"]).all()
    line = frame.geom_type.isin(["LineString", "MultiLineString"]).all()
    stroke = s.get("line_color", s["color"] if line else "none")
    kw = dict(
        alpha=s.get("alpha", 1),
        zorder=s["zorder"],
        linewidth=s.get("line_width", 1 if line else 0.5),
        linestyle=s.get("line_style", "-"),
        aspect=None,
        autolim=False,
    )
    if not line:
        kw["edgecolor"] = stroke
    if point:
        kw.update(marker=s.get("marker", "o"), markersize=s.get("point_area", 30))
    if "column" in s:
        values = frame[s["column"]].to_numpy(dtype=float)
        cmap = plt.get_cmap(s.get("colormap", "viridis"))
        if "bins" in s:
            edges = np.array(s["bins"], float)
            if np.any((values < edges[0]) | (values > edges[-1])):
                raise ValueError("bins 必须覆盖所有有效值")
            norm = colors.BoundaryNorm(edges, cmap.N, clip=True)
        else:
            norm = colors.Normalize(s.get("vmin"), s.get("vmax"))
            norm.autoscale_None(values[np.isfinite(values)])
        kw.update(column=values, norm=norm, cmap=cmap)
    else:
        kw["color"] = stroke if line else s["color"]
    start = len(ax.collections)
    frame.plot(ax=ax, **kw)
    if "label" in s:
        for p, text in zip(frame.geometry, frame[s["label"]]):
            if ax.viewLim.contains(p.x, p.y):
                labels.append((p.x, p.y, str(text), s))
    if s.get("arrow"):
        for curve in frame.explode(index_parts=False).geometry:
            if curve.length:
                a, b = [curve.interpolate(t, normalized=True) for t in (0.54, 0.6)]
                ax.annotate(
                    "",
                    (b.x, b.y),
                    (a.x, a.y),
                    arrowprops=dict(
                        arrowstyle="-|>", color=stroke, lw=kw["linewidth"], alpha=kw["alpha"], shrinkA=0, shrinkB=0
                    ),
                    zorder=s["zorder"] + 0.1,
                )
    return ax.collections[start] if len(ax.collections) > start else None


HALO = [patheffects.withStroke(linewidth=2.5, foreground="white")]


def annotate(ax, labels, avoid, style):
    """以实际字体和轴框计算候选位置，优先保留输入顺序靠前的点名。"""
    ax.figure.draw_without_rendering()
    used = [child.bbox for child in ax.child_axes]
    used.extend(t.get_window_extent() for t in ax.texts if t.get_text())
    used.extend(line.get_window_extent().padded(2) for line in ax.lines if line.get_transform() is ax.transAxes)
    for x, y, _, s in labels:
        u, v = ax.transData.transform((x, y))
        r = np.sqrt(s.get("point_area", 30)) * ax.figure.dpi / 144
        used.append(Bbox.from_extents(u - r, v - r, u + r, v + r))
    for x, y, text, s in labels:
        artist = ax.annotate(
            text,
            (x, y),
            xytext=(0, 0),
            textcoords="offset points",
            va="center",
            color=s.get("text_color", style.font.color),
            fontsize=s.get("font_size", style.font.note),
            path_effects=HALO,
            zorder=100,
            clip_on=True,
        )
        gap = np.sqrt(s.get("point_area", 30)) / 2 + 3
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1), (0, 2), (0, -2)]:
            artist.set_ha("left" if dx > 0 else "right" if dx < 0 else "center")
            artist.set_va("bottom" if dy > 0 else "top" if dy < 0 else "center")
            artist.set_position((dx * gap, dy * gap))
            bounds = artist.get_window_extent().padded(1)
            if not avoid or (
                all(ax.bbox.contains(*p) for p in bounds.get_points()) and not bounds.count_overlaps(used)
            ):
                used.append(bounds)
                break
        else:
            artist.remove()
            import warnings

            warnings.warn(f"无足够空间标注 {text}，请扩大画布或减少标注", stacklevel=3)


def furniture(ax, project, scale, north, size):
    geod = Geod(ellps="WGS84")

    def lonlat(u, v):
        return project.transform(*ax.transLimits.inverted().transform((u, v)), direction="INVERSE", errcheck=True)

    kw = dict(transform=ax.transAxes, ha="center", fontsize=size, path_effects=HALO, zorder=90)
    if scale:
        start = lonlat(0.055, 0.06)

        def distance(w):
            return geod.inv(*start, *lonlat(0.055 + w, 0.06))[2]

        span = distance(0.23)
        power = 10 ** np.floor(np.log10(span))
        meters = max(i * power for i in (1, 2, 5) if i * power <= span)
        lo, hi = 0, 0.23
        for _ in range(32):
            mid = (lo + hi) / 2
            if distance(mid) < meters:
                lo = mid
            else:
                hi = mid
        ax.plot(
            [0.055, 0.055 + hi],
            [0.06, 0.06],
            transform=ax.transAxes,
            color="black",
            lw=2,
            marker="|",
            ms=7,
            path_effects=HALO,
            zorder=89,
        )
        ax.text(0.055 + hi / 2, 0.074, f"{meters / 1000:g} km" if meters >= 1000 else f"{meters:g} m", **kw)
    if north:
        origin = np.array([0.92, 0.83])
        lon, lat, _ = geod.fwd(*lonlat(*origin), 0, 100)
        delta = ax.transLimits.transform(project.transform(lon, lat)) - origin
        tip = origin + 0.09 * delta / np.linalg.norm(delta)
        ax.annotate(
            "",
            tip,
            origin,
            xycoords="axes fraction",
            arrowprops=dict(arrowstyle="simple", facecolor="black", edgecolor="white"),
            zorder=90,
        )
        ax.text(*tip, "N", va="bottom", **kw)


def grid(ax, project, lon, lat, step):
    for i, (a, b) in enumerate(((lon, lat), (lat, lon))):
        if (a[1] - a[0]) / step > 500:
            raise ValueError("经纬网太密，请增大 graticule")
        t = np.linspace(*b, 181)
        for v in np.arange(np.ceil(a[0] / step), np.floor(a[1] / step) + 1) * step:
            fixed = np.full_like(t, v)
            xy = (fixed, t) if i == 0 else (t, fixed)
            ax.plot(
                *project.transform(*xy),
                lw=0.5,
                ls=":",
                color="#354558",
                alpha=0.55,
                zorder=70,
            )


def render(owner, layers, base, lon, lat, width, target, clip, step, scale, north, avoid, inset, coordinates):
    crs = CRS(target)
    project = Transformer.from_crs(4326, crs, always_xy=True)

    def bounds(x, y):
        b = project.transform_bounds(x[0], y[0], x[1], y[1], densify_pts=101, errcheck=True)
        if not np.isfinite(b).all() or b[0] >= b[2] or b[1] >= b[3]:
            raise ValueError("范围超出投影有效区域")
        return b

    left, bottom, right, top = bounds(lon, lat)
    size = owner.style.canvas.size or (width, width * np.clip((top - bottom) / (right - left), 0.4, 2))
    fig, ax = plt.subplots(figsize=size)
    xs, ys = list(lon), list(lat)
    if inset:
        xs.extend(inset["lon_range"])
        ys.extend(inset["lat_range"])
    sources = list(load(layers, base, crs, clip, (min(xs), min(ys), max(xs), max(ys))))

    ranges = {}

    def paint(view, extent):
        x0, y0, x1, y1 = extent
        view.set(xlim=(x0, x1), ylim=(y0, y1), aspect="equal")
        view.set_autoscale_on(False)
        labels = []
        for i, (spec, data, mask) in enumerate(sources):
            s = dict(spec, crs=crs)
            s.setdefault("zorder", i + 1)
            s.setdefault("color", owner.color_palette[i % len(owner.color_palette)])
            if isinstance(data, Path):
                if i in ranges:
                    s["vmin"], s["vmax"] = ranges[i]
                artist = raster(view, data, s, mask, extent)
                ranges[i] = artist.get_clim()
            elif not data.empty:
                artist = features(view, data, s, labels)
            else:
                continue
            if view is ax and artist is not None and "colorbar_label" in s:
                fig.colorbar(artist, ax=ax, label=s["colorbar_label"], shrink=0.8, pad=0.03)
        return labels

    labels = paint(ax, (left, bottom, right, top))
    if step:
        grid(ax, project, lon, lat, step)
    if coordinates:
        ax.set(
            xlabel="Longitude (°)" if crs.is_geographic else f"Easting ({crs.axis_info[0].unit_name})",
            ylabel="Latitude (°)" if crs.is_geographic else f"Northing ({crs.axis_info[1].unit_name})",
        )
        ax.ticklabel_format(style="plain", useOffset=False)
    else:
        ax.set(xlabel="", ylabel="")
        ax.set_xticks([])
        ax.set_yticks([])
    if inset:
        small = ax.inset_axes(inset.get("bounds", (0.63, 0.05, 0.34, 0.35)), zorder=80)
        extent = bounds(inset["lon_range"], inset["lat_range"])
        paint(small, extent)
        small.set(xlabel="", ylabel="")
        small.set_xticks([])
        small.set_yticks([])
        ax.indicate_inset_zoom(small, edgecolor="#223044", alpha=0.8, zorder=75)
    furniture(ax, project, scale, north, owner.style.font.note)
    if labels:
        annotate(ax, labels, avoid, owner.style)
