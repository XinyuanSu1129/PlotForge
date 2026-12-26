"""图层协议与数据读取。普通绘图不会导入 GIS 库。"""

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib import colormaps, colors

KINDS = "terrain hydro geology transport admin site mineral route vector".split()
FIELDS = {
    "source": "path (.tif/.tiff/.geojson/.shp/.zip/.gpkg/.csv/.xls/.xlsx), GeoDataFrame or DataFrame",
    "kind": KINDS,
    "source_crs": "missing CRS or table CRS only; tables default EPSG:4326",
    "layer": "GeoPackage layer name",
    "lon": "table x column",
    "lat": "table y column",
    "color": "Matplotlib color",
    "line_color": "stroke",
    "line_width": "pt",
    "line_style": "Matplotlib linestyle",
    "alpha": "0..1",
    "zorder": "number",
    "marker": "point symbol",
    "point_area": "pt²",
    "label": "point text column",
    "font_size": "pt",
    "text_color": "Matplotlib color",
    "arrow": "bool, route direction",
    "column": "numeric attribute",
    "bins": "strictly increasing class edges, including endpoints",
    "colormap": "Matplotlib name",
    "colorbar_label": "show scale with this title",
    "vmin": "color minimum",
    "vmax": "color maximum",
}
TABLES = {".csv", ".xlsx", ".xls"}
RASTERS = {".tif", ".tiff"}


def _range(key, value, limit):
    a = np.asarray(value, dtype=float)
    if a.shape != (2,) or not -limit <= a[0] < a[1] <= limit:
        raise ValueError(f"{key} 需要 [-{limit}, {limit}] 内递增的两个数")


def validate_map(b):
    for key, limit in (("lon_range", 180), ("lat_range", 90)):
        if key in b:
            _range(key, b[key], limit if b.get("layers") is not None else np.inf)
    for key in ("map_width", "graticule"):
        if b.get(key) is not None and not (np.isfinite(b[key]) and b[key] > 0):
            raise ValueError(f"{key} 必须为正数")
    layers = b.get("layers")
    if layers is None:
        if (
            any(b.get(k) is not None for k in ("clip", "graticule", "inset"))
            or b.get("scale_bar")
            or b.get("north_arrow")
            or b.get("target_crs", "EPSG:4326") != "EPSG:4326"
        ):
            raise ValueError("投影和地图装饰需要 layers")
        return
    if not isinstance(layers, (list, tuple)) or not layers:
        raise ValueError("layers 需要非空列表")
    if (
        b.get("map_tif") is not None
        or b.get("show_provinces")
        or b.get("show_china_boundary")
        or b.get("reinforce_rivers")
        or "color_strength" in b
    ):
        raise ValueError("请在 layers 中声明底图、边界和河流，勿混用旧底图参数")
    try:
        from pyproj import CRS
        from shapely.geometry import Polygon
    except ImportError as exc:
        raise ImportError("图层模式需要 GIS 依赖，请安装 plotforge[maps]") from exc
    clip = b.get("clip")
    if clip is not None and not isinstance(clip, (Path, str, pd.DataFrame)):
        ring = np.asarray(clip, float)
        if (
            ring.ndim != 2
            or ring.shape[1] != 2
            or len(ring) < 3
            or not np.isfinite(ring).all()
            or (np.abs(ring) > [180, 90]).any()
            or not Polygon(ring).is_valid
        ):
            raise ValueError("clip 应为有效经纬度多边形")

    crs = CRS.from_user_input(b.get("target_crs", "EPSG:4326"))
    if not (crs.is_projected or crs.is_geographic):
        raise ValueError("target_crs 需要平面或地理坐标系")
    if b.get("inset") is not None:
        d = b["inset"]
        if not isinstance(d, dict) or d.keys() - {"lon_range", "lat_range", "bounds"}:
            raise ValueError("inset 仅接受 lon_range, lat_range, bounds")
        _range("inset.lon_range", d.get("lon_range"), 180)
        _range("inset.lat_range", d.get("lat_range"), 90)
        if "bounds" in d:
            x, y, w, h = d["bounds"]
            if not (0 <= x < x + w <= 1 and 0 <= y < y + h <= 1):
                raise ValueError("inset.bounds 为轴内 [left,bottom,width,height]")
    for i, s in enumerate(layers):
        if not isinstance(s, dict) or s.get("source") is None:
            raise ValueError(f"layers[{i}] 缺少 source")
        if s.keys() - FIELDS.keys() or s.get("kind", "vector") not in KINDS:
            raise ValueError(f"layers[{i}] 未知字段 {s.keys() - FIELDS.keys()} 或 kind")
        if "source_crs" in s:
            CRS.from_user_input(s["source_crs"])
        src = s["source"]
        if isinstance(src, (Path, str)):
            if Path(src).suffix.lower() not in TABLES | RASTERS | {".json", ".geojson", ".shp", ".gpkg", ".zip"}:
                raise ValueError(f"不支持的地图文件 {src}")
        elif not isinstance(src, pd.DataFrame):
            raise ValueError("source 需要文件或 DataFrame")
        is_raster = isinstance(src, (str, Path)) and Path(src).suffix.lower() in RASTERS
        if is_raster and s.keys() & {"label", "column", "bins", "arrow", "layer"}:
            raise ValueError("栅格不接受矢量字段或路线选项")
        if not is_raster and "column" not in s and s.keys() & {"colorbar_label", "colormap", "vmin", "vmax"}:
            raise ValueError("矢量设色需要 column")
        for k in ("alpha", "line_width", "point_area", "font_size", "zorder", "vmin", "vmax"):
            if k in s and (not np.isfinite(s[k]) or (k not in ("zorder", "vmin", "vmax") and s[k] < 0)):
                raise ValueError(f"layers[{i}].{k} 无效")
        if s.get("alpha", 1) > 1 or s.get("vmin", -np.inf) >= s.get("vmax", np.inf):
            raise ValueError("检查 alpha 或 vmin/vmax")
        for k in ("color", "line_color", "text_color"):
            if k in s and not colors.is_color_like(s[k]):
                raise ValueError(f"{k} 颜色无效")
        if "colormap" in s and s["colormap"] not in colormaps:
            raise ValueError("未知 colormap")
        if "bins" in s:
            edges = np.asarray(s["bins"], float)
            if (
                "column" not in s
                or edges.ndim != 1
                or edges.size < 2
                or not np.isfinite(edges).all()
                or not (np.diff(edges) > 0).all()
                or {"vmin", "vmax"} & s.keys()
            ):
                raise ValueError("bins 需要 column 和严格递增的分界值，勿混用 vmin/vmax")
        if s.get("arrow") and s.get("kind") != "route":
            raise ValueError("arrow 用于 route")
        if isinstance(src, pd.DataFrame):
            vector(src, s)


def vector(src, s, extent=None):
    import geopandas as gpd
    from shapely.geometry import LineString

    crs = s.get("source_crs")
    if isinstance(src, Path):
        suffix = src.suffix.lower()
        if suffix in TABLES:
            src = pd.read_csv(src) if suffix == ".csv" else pd.read_excel(src)
        else:
            options = {"layer": s["layer"]} if "layer" in s else {}
            # 在源坐标系内过滤大文件，避免读取整幅世界地图。
            if extent is not None:
                from pyogrio import read_info
                from pyproj import Transformer

                native = read_info(src, **options)["crs"] or crs
                if native:
                    bounds = Transformer.from_crs(4326, native, always_xy=True).transform_bounds(
                        *extent, densify_pts=101
                    )
                    if np.isfinite(bounds).all() and bounds[2] > bounds[0]:
                        options["bbox"] = bounds
            src = gpd.read_file(src, engine="pyogrio", **options)
    if isinstance(src, gpd.GeoDataFrame):
        if src.crs is None and not crs:
            raise ValueError("矢量缺少 CRS，请指定 source_crs")
        frame = src.set_crs(crs) if crs else src
    else:
        names = {str(k).lower(): k for k in src.columns}

        def coord(key, aliases):
            field = s.get(key, next((names[a] for a in aliases if a in names), None))
            if field not in src:
                raise ValueError(f"请指定 {key} 列")
            return src[field].to_numpy(dtype=float)

        x, y = coord("lon", ("lon", "longitude", "lng", "经度")), coord("lat", ("lat", "latitude", "纬度"))
        if not np.isfinite([x, y]).all():
            raise ValueError("坐标含缺失或非有限值")
        frame = gpd.GeoDataFrame(src.copy(), geometry=gpd.points_from_xy(x, y), crs=crs or 4326)
        if frame.crs.is_geographic and ((abs(x) > 180).any() or (abs(y) > 90).any()):
            raise ValueError("经纬度越界，请检查列顺序和 source_crs")
        if s.get("kind") == "route":
            if len(x) < 2:
                raise ValueError("route 至少需要两个点")
            frame = gpd.GeoDataFrame(geometry=[LineString(zip(x, y))], crs=frame.crs)
    for key in ("column", "label"):
        if key in s and s[key] not in frame:
            raise ValueError(f"{key} 找不到字段 {s[key]}")
    if "column" in s:
        values = frame[s["column"]].to_numpy(dtype=float)
        if np.isinf(values).any() or (len(values) and np.isnan(values).all()):
            raise ValueError("column 需要有限数值")
    if "label" in s and not frame.geom_type.eq("Point").all():
        raise ValueError("label 需要点图层")
    if s.get("kind") == "route" and not frame.geom_type.isin(["LineString", "MultiLineString"]).all():
        raise ValueError("route 需要线或有序坐标表")
    return frame


def load(layers, base, crs, clip, extent):
    import geopandas as gpd
    from shapely.geometry import Polygon

    def resolve(src):
        return Path(base or ".") / src if isinstance(src, (Path, str)) else src

    mask = None
    if clip is not None:
        region = (
            vector(resolve(clip), {})
            if isinstance(clip, (Path, str, gpd.GeoDataFrame))
            else gpd.GeoDataFrame(geometry=[Polygon(clip)], crs=4326)
        )
        if (
            region.empty
            or not region.geom_type.isin(["Polygon", "MultiPolygon"]).all()
            or not region.is_valid.all()
        ):
            raise ValueError("clip 需要有效多边形")
        from shapely import union_all

        mask = union_all(region.to_crs(crs).geometry)
    for s in layers:
        src = resolve(s["source"])
        if isinstance(src, Path) and src.suffix.lower() in RASTERS:
            yield s, src, mask
        else:
            frame = vector(src, s, extent).to_crs(crs)
            if mask is not None:
                frame = gpd.clip(frame, mask, keep_geom_type=True)
            yield s, frame, mask
