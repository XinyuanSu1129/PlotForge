"""Common, lightweight chart overlays. No refitting or modification of source data."""

from collections.abc import Mapping, Sequence
from dataclasses import fields
from difflib import get_close_matches
from numbers import Integral, Real
from pathlib import Path
import numpy as np
from PIL import Image
from matplotlib.colors import is_color_like
from matplotlib.lines import Line2D
from .. import annotations as marks
from ..annotations.geometry import Mark, transform
from ..annotations.labels import panels
from ..data.errors import ParameterError, ParameterTypeError
from ..styles.config import families

MARKS = {cls.__name__.lower(): cls for cls in (
    marks.Text, marks.Line, marks.Arrow, marks.Connector, marks.Circle, marks.Rectangle,
    marks.Ellipse, marks.Arc, marks.Polygon, marks.Curve, marks.Sector, marks.Dimension,
    marks.Bracket, marks.Angle,
)}
# "line" uses paired vectors, "segment" supports two endpoints.
MARKS["segment"] = MARKS.pop("line")
COMMON = {"panel", "name", "coordinates", "alpha", "zorder", "clip"}
SERIES = {
    "line": ("x y", "line_color line_width line_style marker marker_size label"),
    "hline": ("y", "span line_color line_width line_style"),
    "vline": ("x", "span line_color line_width line_style"),
    "scatter": ("x y", "point_color point_area marker edge_color line_width label"),
    "bar": ("x y", "fill_color edge_color line_width bar_width label bottom"),
    "band": ("x lower upper", "fill_color edge_color line_width label"),
    "image": ("source bounds", "interpolation"),
    "inset": ("bounds overlays", "xlim ylim xlabel ylabel title"),
}
ALIASES = {"line_width": "linewidth", "line_style": "linestyle", "line_color": "color",
           "font_size": "fontsize", "edge_color": "edgecolor", "fill_color": "facecolor",
           "font_weight": "fontweight"}
COORDINATES = ("data", "axes", "figure", "mixed", "mixed_y", "points", "pixels", "pixel", "pt", "mm")


def overlay_schema():
    """JSON-ready overlay contract. Mark coordinates and data vectors are independent."""
    from dataclasses import MISSING
    kinds = {}
    for key, (required, optional) in SERIES.items():
        common = COMMON if key != "inset" else {"panel", "name", "coordinates", "zorder"}
        if key in ("hline", "vline"):
            common = COMMON - {"coordinates"}
        kinds[key] = {"required": required.split(), "optional": sorted(set(optional.split()) | common |
                      ({"autoscale"} if key in ("line", "scatter", "bar", "band") else set()))}
    for key, cls in MARKS.items():
        preferred = {v: k for k, v in ALIASES.items()}
        req = [preferred.get(f.name, f.name) for f in fields(cls)
               if f.default is MISSING and f.default_factory is MISSING]
        opt = [preferred.get(f.name, f.name) for f in fields(cls) if f.name not in req]
        kinds[key] = {"required": req, "optional": sorted((set(opt) | {"name"}) - set(req))}
    return {"kinds": kinds, "coordinate_systems": list(COORDINATES),
            "default_coordinates": "data (image/inset: axes)", "panel": "zero-based axes; excludes colorbars",
            "limits": "preserved by default; autoscale=True for data series; inset series autoscale",
            "bounds": "[left, bottom, width, height] (positive width/height)",
            "3d": "2D overlays only, coordinates axes or figure",
            "guide": "docs/OVERLAYS.md", "example": "examples/recipes/lightweight_overlays.py"}


def _error(path, expected, value, suggestion, *, type_error=False):
    cls = ParameterTypeError if type_error else ParameterError
    raise cls("overlays", path, expected, repr(value)[:160], suggestion)


def _finite(path, value, low=None, high=None):
    if (not isinstance(value, Real) or isinstance(value, bool) or not np.isfinite(value)
            or low is not None and value < low or high is not None and value > high):
        _error(path, f"有限数值，范围 {low if low is not None else '-∞'} 至 {high if high is not None else '∞'}",
               value, "核对数值与单位")


def _coords(path, value, size):
    try:
        a = np.asarray(value, dtype=float)
    except (ValueError, TypeError):
        _error(path, f"{size} 个有限坐标", value, "使用数值列表")
    if a.shape != (size,) or not np.isfinite(a).all():
        _error(path, f"{size} 个有限坐标", value, "核对坐标长度")


def _line_style(path, value):
    try:
        Line2D([], [], linestyle=value)
    except (ValueError, TypeError):
        _error(path, "有效线型", value, "例如 '-', '--', '-.', ':'")


def normalize_overlay(value, path="overlays"):
    """Return validated copy; keep source arrays and images by reference."""
    if isinstance(value, Mark):
        return value
    if not isinstance(value, Mapping):
        _error(path, "含 kind 的字典或标注对象", value, "例如 {'kind':'line','x':[0,1],'y':[0,1]}",
               type_error=True)
    spec = dict(value)
    kind = spec.get("kind")
    schema = overlay_schema()["kinds"]
    if not isinstance(kind, str) or kind not in schema:
        _error(path + ".kind", "已支持的轻量图形类型", kind,
               f"可选 {', '.join(schema)}", type_error=True)
    if kind == "line" and ("start" in spec or "end" in spec):
        # Keep endpoint segments distinct from paired data curves.
        spec["kind"] = "segment"
        return normalize_overlay(spec, path)
    allowed = set(schema[kind]["required"] + schema[kind]["optional"]) | {"kind"}
    if kind in MARKS:
        allowed |= {f.name for f in fields(MARKS[kind])}
    for key in spec:
        if key not in allowed:
            _error(f"{path}.{key}", f"{kind} 支持的参数", key,
                   f"相近参数 {get_close_matches(key, sorted(allowed))}；查 pf.overlay_schema()",
                   type_error=True)
    for key in schema[kind]["required"]:
        if key not in spec:
            _error(f"{path}.{key}", "必填参数", None, f"查 {kind} 的 pf.overlay_schema()", type_error=True)
    if kind in ("hline", "vline"):
        span = spec.pop("span", (0,1))
        _coords(path+".span", span, 2)
        if not 0 <= span[0] <= span[1] <= 1:
            _error(path+".span", "0 <= start <= end <= 1", span, "span 表示沿轴的可见比例")
        var = "y" if kind == "hline" else "x"
        number = spec.pop(var)
        _finite(path+"."+var, number)
        spec.update(kind="segment", coordinates="mixed_y" if kind=="hline" else "mixed",
                    start=(span[0],number) if kind=="hline" else (number,span[0]),
                    end=(span[1],number) if kind=="hline" else (number,span[1]))
        return normalize_overlay(spec, path)
    panel = spec.get("panel", 0)
    if not isinstance(panel, Integral) or isinstance(panel, bool) or panel < 0:
        _error(path+".panel", "从 0 开始的非负整数", panel, "选择目标坐标轴")
    if "name" in spec and (not isinstance(spec["name"], str) or not spec["name"].strip()):
        _error(path+".name", "非空字符串", spec["name"], "使用唯一图元名")
    coords = spec.get("coordinates", "axes" if kind in ("image", "inset") else "data")
    if isinstance(coords, list):
        coords = tuple(coords)
    if not (isinstance(coords, str) and coords in COORDINATES or isinstance(coords, tuple)
            and len(coords) == 2 and all(isinstance(c, str) and c in COORDINATES for c in coords)):
        _error(path+".coordinates", "坐标系名称或两分量坐标系", coords, "例如 data、axes、figure")
    spec["coordinates"] = coords
    for key in ("alpha", "line_width", "linewidth", "marker_size", "point_area", "font_size", "fontsize", "zorder"):
        if key in spec:
            _finite(path+"."+key, spec[key], None if key == "zorder" else 0, 1 if key == "alpha" else None)
    for key in ("clip", "autoscale"):
        if key in spec and not isinstance(spec[key], bool):
            _error(path+"."+key, "布尔值", spec[key], "使用 True/False")
    for key in ("line_style", "linestyle"):
        if key in spec:
            _line_style(path+"."+key, spec[key])
    for key in ("line_color", "point_color", "fill_color", "edge_color", "color", "facecolor", "edgecolor"):
        if key in spec and spec[key] is not None and not is_color_like(spec[key]):
            _error(path+"."+key, "有效单一颜色", spec[key], "例如 '#608D90'")
    if kind in ("line", "scatter", "bar", "band"):
        cols = ("x", "lower", "upper") if kind == "band" else ("x", "y")
        try:
            shapes = {k: np.shape(spec[k]) for k in cols}
        except (TypeError, ValueError):
            _error(path+"."+", ".join(cols), "非空、等长的一维观测", "不规则数组", "核对每列数据")
        if len(set(shapes.values())) != 1 or any(len(s) != 1 or s[0] == 0 for s in shapes.values()):
            _error(path+"."+", ".join(cols), "非空、等长的一维观测", shapes, "每项叠图拥有独立数据，不必与主图等长")
        try:
            a = np.array([spec[k] for k in cols[1:]], dtype=float)
        except (ValueError, TypeError):
            _error(path+"."+", ".join(cols[1:]), "数值序列", shapes, "核对观测值")
        if np.isinf(a).any():
            _error(path+"."+", ".join(cols[1:]), "有限数值或 NaN（断点）", shapes, "去除无穷值或记录缺失")
        if kind == "band" and np.any(a[0] > a[1]):
            _error(path+".lower, upper", "lower <= upper", shapes, "核对区间上下界")
        if spec.get("autoscale") and coords != "data":
            _error(path+".autoscale", "仅 data 坐标可自动扩展数据范围", coords, "非数据坐标使用 autoscale=False")
    if kind in ("image", "inset"):
        _coords(path+".bounds", spec["bounds"], 4)
        if min(spec["bounds"][2:]) <= 0:
            _error(path+".bounds", "正宽高", spec["bounds"], "使用 [left,bottom,width,height]")
        if kind == "inset":
            if coords != "axes":
                _error(path+".coordinates", "axes", coords, "插图位置采用目标轴的比例坐标")
            spec["overlays"] = normalize_overlays(spec["overlays"], path+".overlays")
            for i, item in enumerate(spec["overlays"]):
                if isinstance(item, Mark):
                    if item.panel != 0 or isinstance(item, marks.Connector):
                        _error(path+f".overlays[{i}].panel", "插图内单轴标注", item.panel, "使用 panel=0；跨轴连线在主图添加")
                elif item.get("panel", 0) != 0 or item["kind"] in ("inset", "connector") or "name" in item:
                    _error(path+f".overlays[{i}]", "插图内单轴图层（不嵌套、不命名）", item, "在主图命名插图本身")
        elif isinstance(spec["source"], (str, Path)) and not Path(spec["source"]).expanduser().is_file():
            _error(path+".source", "存在的本地图片路径", spec["source"], "核对图片位置")
    if kind in MARKS:
        for key in ("start", "end", "center", "origin", "position"):
            if key in spec and (key not in ("start","end") or kind not in ("angle", "sector")):
                _coords(path+"."+key, spec[key], 2)
        for key in ("radius", "width", "height"):
            if key in spec and spec[key] is not None and kind not in ("bracket",):
                _finite(path+"."+key, spec[key], 0)
                if spec[key] == 0 and key == "radius" and kind in ("circle", "sector"):
                    _error(path+"."+key, "正半径", spec[key], "使用大于0的值")
        if kind in ("angle", "sector"):
            for key in ("start","end"):
                _finite(path+"."+key, spec[key])
        if kind in ("polygon", "curve"):
            try:
                vertices = np.asarray(spec["vertices"],dtype=float)
            except (TypeError,ValueError):
                _error(path+".vertices", "N×2 有限坐标", spec["vertices"], "每行一个二维点")
            if vertices.ndim != 2 or vertices.shape[1] != 2 or len(vertices) < 2 or not np.isfinite(vertices).all():
                _error(path+".vertices", "至少两行二维有限坐标", spec["vertices"], "每行一个二维点")
        # Constructor field names are deliberately compatible with existing annotations.
        aliases = dict(ALIASES)
        native = {f.name for f in fields(MARKS[kind])}
        aliases = {k:v for k,v in aliases.items() if v in native}
        args = {}
        for k, v in spec.items():
            if k in ("name", "kind"):
                continue
            dst = aliases.get(k, k)
            if dst in args:
                _error(path+"."+k, "同义参数只指定一次", k, f"保留 {k} 或 {dst} 之一")
            args[dst] = v
        try:
            MARKS[kind](**args)
        except TypeError as exc:
            _error(path, f"{kind} 标注参数", str(exc), "查 pf.overlay_schema()", type_error=True)
    return spec


def normalize_overlays(values, path="overlays"):
    if values is None:
        return []
    if not isinstance(values, Sequence) or isinstance(values, (str, bytes)):
        _error(path, "图层列表", values, "例如 [{'kind':'line', ...}]", type_error=True)
    result = [normalize_overlay(v, f"{path}[{i}]") for i,v in enumerate(values)]
    names = [v["name"] for v in result if isinstance(v, dict) and "name" in v]
    if len(names) != len(set(names)):
        _error(path+".name", "唯一名称", names, "每个图元使用不同名称")
    return result


def _axis(editor, panel, coordinates, path):
    axes = [editor._overlay_target] if hasattr(editor, '_overlay_target') else panels(editor.figure)
    if not 0 <= panel < len(axes):
        _error(path+".panel", f"0 至 {len(axes)-1}", panel, "核对目标轴；色条不计入编号")
    ax = axes[panel]
    if ax.name == "3d":
        if coordinates not in ("axes", "figure"):
            _error(path+".coordinates", "3D 图的 axes 或 figure", coordinates, "本接口只叠加二维轻量图层")
        # A transparent, flat child axis keeps patches out of Axes3D's depth sorting.
        if not hasattr(ax, "_plotforge_overlay_axis"):
            child = ax.inset_axes([0,0,1,1], zorder=100)
            child.set_axis_off()
            child.patch.set_visible(False)
            child._plotforge_overlay_child = True
            ax._plotforge_overlay_axis = child
        ax = ax._plotforge_overlay_axis
    return ax


def _render(editor, spec, path):
    if isinstance(spec, Mark):
        ax = _axis(editor, spec.panel, spec.coordinates, path)
        return spec.render(ax)
    kind = spec["kind"]
    kw = {k:v for k,v in spec.items() if k not in {"kind", "name", "panel", "coordinates", "autoscale"}}
    ax = _axis(editor, spec.get("panel", 0), spec["coordinates"], path)
    if kind in MARKS:
        native = {f.name for f in fields(MARKS[kind])}
        obj = MARKS[kind](coordinates=spec["coordinates"], **{ALIASES.get(k,k) if ALIASES.get(k,k) in native else k:v
                                  for k,v in kw.items()})
        return obj.render(ax)
    auto = spec.get("autoscale", False)
    limits = ax.get_xlim(), ax.get_ylim()
    flags = ax.get_autoscalex_on(), ax.get_autoscaley_on()
    datalim = ax.dataLim.frozen()
    aspect = ax.get_aspect()
    # Draw in existing coordinates and never widen the parent axes without explicit permission.
    opts = dict(transform=transform(ax, spec["coordinates"]), alpha=kw.pop("alpha", 1),
                zorder=kw.pop("zorder", 8), clip_on=kw.pop("clip", True))
    try:
        if kind == "line":
            item = ax.plot(kw.pop("x"), kw.pop("y"), **opts, **{
                {"line_color":"color","line_width":"linewidth","line_style":"linestyle","marker_size":"markersize"}.get(k,k):v
                for k,v in kw.items()})[0]
        elif kind == "scatter":
            item = ax.scatter(kw.pop("x"), kw.pop("y"), **opts, **{
                {"point_color":"color","point_area":"s","line_width":"linewidths","edge_color":"edgecolors"}.get(k,k):v
                for k,v in kw.items()})
        elif kind == "bar":
            item = ax.bar(kw.pop("x"), kw.pop("y"), **opts, **{
                {"fill_color":"color","edge_color":"edgecolor","line_width":"linewidth","bar_width":"width"}.get(k,k):v
                for k,v in kw.items()})
        elif kind == "band":
            item = ax.fill_between(kw.pop("x"),kw.pop("lower"),kw.pop("upper"), **opts, **{
                {"fill_color":"color","edge_color":"edgecolor","line_width":"linewidth"}.get(k,k):v
                for k,v in kw.items()})
        elif kind == "image":
            source = kw.pop("source")
            if isinstance(source, (str, Path)):
                with Image.open(Path(source).expanduser()) as im:
                    source = np.array(im.convert("RGBA"))
            left,bottom,width,height = kw.pop("bounds")
            item = ax.imshow(source, extent=(left,left+width,bottom,bottom+height), origin="upper",
                             aspect=aspect, **opts, **kw)
        else:  # lightweight inset, not a second statistical pipeline
            child = ax.inset_axes(kw.pop("bounds"), zorder=opts["zorder"])
            try:
                nested = kw.pop("overlays")
                for j, v in enumerate(nested):
                    if isinstance(v, Mark):
                        v.render(child)
                    else:
                        v = dict(v)
                        if v.get("panel",0) != 0 or v["kind"] == "inset":
                            _error(path+f".overlays[{j}]", "单轴轻量图层", v, "插图不递归嵌套")
                        # Render against exactly the child, not the primary axis.
                        proxy = _InsetEditor(editor.figure, child)
                        if v["kind"] in ("line","scatter","bar","band") and v["coordinates"] == "data":
                            v.setdefault("autoscale", True)
                        _render(proxy, v, path+f".overlays[{j}]")
                child.set(**kw)
                child.tick_params(direction="in", top=True, right=True, labelsize=9)
                for spine in child.spines.values():
                    spine.set_visible(True)
                for label in (*child.get_xticklabels(), *child.get_yticklabels(), child.title,
                              child.xaxis.label,child.yaxis.label):
                    label.set_fontfamily(families(None,None))
                item = child
            except Exception:
                child.remove()
                raise
    finally:
        if auto:
            ax.autoscale(enable=True)
        else:
            ax.dataLim.set(datalim)
            ax.set_xlim(limits[0], emit=False, auto=flags[0])
            ax.set_ylim(limits[1], emit=False, auto=flags[1])
        ax.set_aspect(aspect)
    return item


class _InsetEditor:
    def __init__(self, figure, child):
        self.figure = figure
        self._overlay_target = child


def add_overlay(editor, spec, *, path="overlays"):
    spec = normalize_overlay(spec, path)
    name = spec.get("name") if isinstance(spec, dict) else None
    if name and name in editor.elements:
        _error(path+".name", "尚未使用的图元名", name, "改名或先 remove")
    if name and isinstance(spec, dict) and spec["kind"] in ("bar","dimension","bracket","angle"):
        _error(path+".name", "单个 Artist 可命名", name, "复合图层请分别操作返回的图元")
    try:
        item = _render(editor, spec, path)
    except (ParameterError, ParameterTypeError):
        raise
    except (ValueError, TypeError, IndexError, OSError, AttributeError) as exc:
        _error(path, "可绘制的图层参数", str(exc), "核对 kind 的 pf.overlay_schema()、坐标及原始错误")
    if name:
        editor.register(name, item)
    return item
