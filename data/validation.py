"""统一输入协议。保留时间列，分类编码不做静默数值化。"""

import inspect
import difflib
import numpy as np
import pandas as pd
from matplotlib.colors import is_color_like
from .naming import normalize_keywords


# Shared by validation and catalog. 同一份清单用于参数校验和检索。
CURVE_OPTIONS = {
    "plot_line": [
        "custom_xticks",
        "custom_yticks",
        "x_rotation",
        "y_rotation",
        "invert_x",
        "invert_y",
        "target_index",
        "annotate_text",
        "fill_area",
        "fill_color",
        "fill_alpha",
        "x_marker_range",
        "x_marker",
        "x_marker_color",
        "x_marker_size",
        "x_marker_interval",
        "y_marker_range",
        "y_marker",
        "y_marker_color",
        "y_marker_size",
        "y_marker_interval",
        "expression",
        "expression_marker",
        "expression_marker_color",
        "expression_marker_size",
        "expression_marker_interval",
        "max_show",
        "max_show_marker",
        "max_show_label",
        "max_show_color",
        "max_show_size",
        "max_show_text",
        "min_show",
        "min_show_marker",
        "min_show_label",
        "min_show_color",
        "min_show_size",
        "min_show_text",
    ],
    "plot_scatter": [
        "custom_xticks",
        "custom_yticks",
        "x_rotation",
        "y_rotation",
        "invert_x",
        "invert_y",
        "target_index",
        "annotate_text",
        "face_colors",
        "edge_colors",
        "x_marker_range",
        "x_marker",
        "x_marker_color",
        "x_marker_size",
        "x_marker_interval",
        "y_marker_range",
        "y_marker",
        "y_marker_color",
        "y_marker_size",
        "y_marker_interval",
        "expression",
        "expression_marker",
        "expression_marker_color",
        "expression_marker_size",
        "expression_marker_interval",
        "max_show",
        "max_show_marker",
        "max_show_label",
        "max_show_color",
        "max_show_size",
        "max_show_text",
        "min_show",
        "min_show_marker",
        "min_show_label",
        "min_show_color",
        "min_show_size",
        "min_show_text",
    ],
}


def columns(name, **values):
    lengths = {}
    for k, v in values.items():
        a = np.asarray(v)
        if a.ndim != 1 or not a.size:
            raise ValueError(f"{name} 的 {k} 需要非空一维序列，收到 {a.shape}")
        lengths[k] = len(a)
        if pd.isna(a).any() or (a.dtype.kind in "iuf" and not np.isfinite(a).all()):
            raise ValueError(f"{name} 的 {k} 含缺失或无穷值，请先处理")
    if len(set(lengths.values())) > 1:
        raise ValueError(f"{name} 数据长度不一致 {lengths}，每个横坐标需有对应值")


def prepare(method, args, kw, style):
    """data=表时仅将数据参数的列名解析为向量。Resolve columns before binding."""
    name = method.__name__
    params = inspect.signature(method)
    kw = normalize_keywords(method, kw)
    data = None if "data" in params.parameters else kw.pop("data", None)
    if isinstance(data, dict) and "data_dic" in params.parameters:
        if "data_dic" in kw:
            raise ValueError("data 和 data_dic 不能同时使用")
        kw["data_dic"] = data
        data = None
    if data is not None and not isinstance(data, pd.DataFrame):
        raise TypeError("data 需要 DataFrame 或表格字典")
    if (
        name in ("plot_line", "plot_scatter")
        and len(args) == 2
        and not isinstance(args[0], (dict, pd.DataFrame, type(None)))
    ):
        if "x" in kw or "y" in kw:
            raise ValueError("x、y 不能重复传入")
        kw.update(zip(("x", "y"), args))
        args = ()
    keys = "angles categories first second truth scores changes estimate start end x y z u v values labels lower upper sizes y_true y_pred y_score observed predicted groups xerr yerr before after size samples left right".split()
    if data is not None:
        if name in ("plot_strip", "plot_raincloud") and not args and "groups" not in kw:
            from .tables import grouped

            args = (grouped(data, kw.pop("group"), kw.pop("value")),)
        if name in ("plot_bubble_matrix", "plot_ternary") and not args and not ("values" in kw or "parts" in kw):
            args = (data,)
        for k in keys:
            if isinstance(kw.get(k), str) and k in params.parameters.keys() | {"x", "y"}:
                if kw[k] not in data:
                    raise ValueError(f"{name} 无此列 {kw[k]}，可用 {list(data)}")
                kw[k] = data[kw[k]].to_numpy()
    if name in ("plot_scatter", "plot_line") and ("x" in kw or "y" in kw):
        if not {"x", "y"} <= kw.keys() or "data_df" in kw or "data_dic" in kw:
            raise ValueError("请只传入成对 x、y 或单张表")
        x, y = kw.pop("x"), kw.pop("y")
        columns(name, x=x, y=y)
        kw["data_df"] = pd.DataFrame(dict(x=x, y=y))
        data = None
    if data is not None:
        if "data_dic" in params.parameters:
            if "data_dic" in kw or "data_df" in kw:
                raise ValueError("请只选一种数据输入")
            kw["data_dic"] = {"Untitled": data}
        elif not args and not any(k in kw for k in keys):
            args = tuple(data[c].to_numpy() for c in data)
    if name in ("plot_line", "plot_scatter"):
        allowed = set(params.parameters) | set(CURVE_OPTIONS[name])
        for key in kw.keys() - allowed:
            raise TypeError(f"{name} 未知参数 {key}，相近参数 {difflib.get_close_matches(key, allowed)}")
    try:
        bound = params.bind(None, *args, **kw).arguments
    except TypeError as e:
        bad = next((k for k in kw if k not in params.parameters), None)
        raise TypeError(
            f"{name} {e} " + (f"相近参数 {difflib.get_close_matches(bad, params.parameters)}" if bad else "")
        ) from e
    if (
        "x" in bound
        and "y" in bound
        and name
        not in (
            "plot_contour",
            "plot_surface",
            "plot_wireframe",
            "plot_stream",
            "plot_quiver",
            "plot_panels",
            "plot_stackarea",
            "plot_mean_ci",
        )
    ):
        columns(name, x=bound["x"], y=bound["y"])
    if name in ("plot_line", "plot_scatter") and bound.get("data_df") is not None:
        frame = bound["data_df"]
        if frame.shape[1] < 2:
            raise ValueError(f"{name} 需要至少两列")
        bound.update(x=frame.iloc[:, 0], y=frame.iloc[:, 1])
    if name in ("plot_line", "plot_scatter") and "x" in bound:
        columns(name, x=bound["x"], y=bound["y"])
    if name in ("plot_grouped_bar", "plot_stacked_bar"):
        vals = np.asarray(bound["values"])
        if vals.ndim != 2 or vals.shape[1] != len(bound["labels"]):
            raise ValueError("每个系列都应与类别数一致")
        if bound.get("series") is not None and len(bound["series"]) != len(vals):
            raise ValueError("系列名称数量不符")
    if name in (
        "plot_lollipop",
        "plot_waterfall",
        "plot_dumbbell",
        "plot_pareto",
        "plot_funnel",
        "plot_donut",
        "plot_forest",
        "plot_timeline",
    ):
        columns(
            name,
            **{
                k: v
                for k, v in bound.items()
                if k
                in ("labels", "values", "before", "after", "changes", "estimate", "lower", "upper", "start", "end")
            },
        )
    validate_shapes(name, bound)
    for k in "xyz":
        axis = getattr(style, k)
        if axis.scale == "log" and k in bound and np.any(np.asarray(bound[k]) <= 0):
            raise ValueError(f"{k} 对数轴要求正值")
        if axis.labels is not None and (axis.ticks is None or len(axis.labels) != len(axis.ticks)):
            raise ValueError(f"{k} 刻度与标签数必须一致")
    return args, kw, bound


def _numeric(name, value):
    try:
        a = np.asarray(value, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name} 需要数值数组") from e
    if not a.size or not np.isfinite(a).all():
        raise ValueError(f"{name} 需要非空且有限的数值")
    return a


def validate_shapes(name, b):
    """Cheap structural checks only. Never transform or infer scientific data."""
    if name == "plot_mean_ci":
        columns(name, x=b["x"])
        a = _numeric("samples", b["samples"])
        n = len(b["x"])
        if a.ndim != 2 or a.shape[0] < 2 or a.shape[1] != n:
            raise ValueError(f"samples 需要 (重复次数>=2, len(x)={n})，收到 {a.shape}；每行一次重复，必要时显式转置 .T")
        if not 0 < b.get("confidence", .95) < 1:
            raise ValueError("confidence 必须为 0–1 的比例")
    elif name == "plot_band":
        columns(name, x=b["x"], y=b["y"], lower=b["lower"], upper=b["upper"])
        if np.any(np.asarray(b["lower"]) > np.asarray(b["upper"])):
            raise ValueError("lower 不能大于 upper")
        if b.get("where") is not None and np.shape(b["where"]) != (len(b["x"]),):
            raise ValueError("where 需要与 x 等长的布尔掩码")
    elif name == "plot_errorbar":
        n = len(b["x"])
        for k in ("xerr", "yerr"):
            if b.get(k) is not None:
                a = _numeric(k, b[k])
                if a.shape not in ((), (n,), (2, n)) or np.any(a < 0):
                    raise ValueError(f"{k} 需要非负标量、({n},) 或 (2,{n})，收到 {a.shape}")
    elif name == "plot_ternary":
        a = _numeric("parts", b["parts"])
        if a.ndim != 2 or a.shape[1] != 3 or np.any(a < 0) or np.any(a.sum(axis=1) <= 0):
            raise ValueError(f"parts 需要 N×3 非负数组且每行和大于零，收到 {a.shape}")
        if len(b.get("labels", ("A", "B", "C"))) != 3:
            raise ValueError("labels 需要三个顶点名称")
    elif name in {"plot_surface", "plot_wireframe", "plot_contour", "plot_quiver", "plot_stream"}:
        x, y = np.asarray(b["x"]), np.asarray(b["y"])
        if x.ndim == y.ndim == 1:
            shape = (len(y), len(x))
        elif x.ndim == y.ndim == 2 and x.shape == y.shape:
            shape = x.shape
        else:
            raise ValueError("x、y 需要两条一维坐标或同形二维网格")
        for key in ("z", "u", "v"):
            if key in b and np.shape(b[key]) != shape:
                raise ValueError(f"{key} 需要 shape={shape}（行对应 y，列对应 x），收到 {np.shape(b[key])}")
    elif name in {"plot_panels", "plot_stackarea"}:
        columns(name, x=b["x"])
        a = np.asarray(b["values"])
        if a.ndim != 2 or not a.size or a.shape[1] != len(b["x"]):
            raise ValueError(f"values 需要 (系列数, len(x)={len(b['x'])})，收到 {a.shape}")
        key = "titles" if name == "plot_panels" else "labels"
        if b.get(key) is not None and len(b[key]) != a.shape[0]:
            raise ValueError(f"{key} 数量应等于系列数")
        if b.get("errors") is not None and np.shape(b["errors"]) not in (a.shape, (a.shape[0], 2, a.shape[1])):
            raise ValueError("errors 需要与 values 同形，或 (系列数,2,len(x)) 的非对称误差")
    elif name in {"plot_bland_altman", "plot_contingency", "plot_residuals",
                  "plot_confusion", "plot_precision_recall", "plot_slope", "plot_dual_axis",
                  "plot_scatter3d", "plot_trajectory3d"}:
        keys = {
            "plot_bland_altman": ("first", "second"), "plot_contingency": ("first", "second"),
            "plot_residuals": ("observed", "predicted"), "plot_confusion": ("y_true", "y_pred"),
            "plot_precision_recall": ("truth", "scores"), "plot_slope": ("labels", "before", "after"),
            "plot_dual_axis": ("x", "left", "right"), "plot_scatter3d": ("x", "y", "z"),
            "plot_trajectory3d": ("x", "y", "z"),
        }[name]
        # Missing paired categorical values retain historical handling; check shape only.
        shape = [np.shape(b[k]) for k in keys]
        if any(len(a) != 1 or not a[0] for a in shape) or len(set(shape)) != 1:
            raise ValueError(f"{name} 的 {keys} 需要等长非空一维序列，收到 {shape}")
        if name == "plot_scatter3d":
            for key in ("hue", "size"):
                if b.get(key) is not None and np.ndim(b[key]) != 0 and np.shape(b[key]) != shape[0]:
                    raise ValueError(f"{key} 需要标量或与 x 同长度")
    elif name == "plot_bubble_matrix":
        a = np.asarray(b["values"])
        if a.ndim != 2 or not a.size:
            raise ValueError("values 需要非空二维矩阵")
        for key, length in (("rows", a.shape[0]), ("columns", a.shape[1])):
            if b.get(key) is not None and len(b[key]) != length:
                raise ValueError(f"{key} 需要 {length} 个标签")


def palette(colors):
    if not colors or not all(is_color_like(x) for x in colors):
        raise ValueError("调色板不能为空，且每项须为有效颜色")
