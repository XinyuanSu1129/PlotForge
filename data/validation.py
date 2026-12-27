"""统一输入协议。保留时间列，分类编码不做静默数值化。"""

import inspect
import difflib
import numpy as np
import pandas as pd
from matplotlib.colors import is_color_like
from matplotlib import colormaps
from numbers import Real
from .errors import ParameterError, ParameterTypeError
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


def _examples(mask, limit=5):
    """Report one-based positions without dumping input arrays."""
    coords = np.argwhere(mask)
    return [int(row[0]) + 1 if len(row) == 1 else tuple(int(i) + 1 for i in row)
            for row in coords[:limit]]


def columns(name, **values):
    lengths = {}
    for k, v in values.items():
        # Check original scalar types before mixed strings can stringify NaN.
        try:
            a = np.asarray(v, dtype=object)
        except (ValueError, TypeError) as exc:
            raise ParameterError(name, k, "非空一维序列", type(v).__name__,
                                 "检查嵌套长度与数据类型") from exc
        if a.ndim != 1 or not a.size:
            raise ParameterError(name, k, "非空一维序列", f"shape={a.shape}",
                                 "传入一维列；多系列使用相应矩阵接口")
        lengths[k] = len(a)
        missing = np.asarray(pd.isna(a), dtype=bool)
        nonfinite = np.array([isinstance(x, Real) and not np.isfinite(x) for x in a], dtype=bool)
        invalid = missing | nonfinite
        if invalid.any():
            raise ParameterError(name, k, "无缺失或无穷值", f"{int(invalid.sum())} 项异常；位置（从1计）{_examples(invalid)}",
                                 "核对原始数据；按研究设计处理缺失值，并对配对列使用相同掩码")
    if len(set(lengths.values())) > 1:
        raise ParameterError(name, ", ".join(lengths), "每组配对序列等长",
                             f"长度 {lengths}", "检查配对关系、筛选掩码或列选择；不要截断或补造观测")


def sankey_stages(source, target, via):
    """每个阶段一列，保留混合类型的类别及原始行顺序。"""
    if via is None:
        return source, target
    middle = np.asarray(via, dtype=object)
    if (middle.ndim not in (1, 2) or not middle.size
            or not all(pd.api.types.is_hashable(item) for item in middle.flat)):
        raise ParameterError("plot_sankey", "via", "(N,) 或 (S,N)", f"shape={middle.shape}",
                             "单个阶段传一维列，多个阶段按顺序传入等长列")
    return source, *np.atleast_2d(middle), target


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
    from ..catalog.advanced import METHODS as ADVANCED_METHODS
    # Only named vector fields are allowed to resolve DataFrame columns.
    # Matrix, polygon and configuration inputs remain explicit objects.
    keys.extend(ADVANCED_METHODS.get(name, {}).get("column_fields", ()))
    if name in ("plot_sankey", "plot_volcano", "plot_dependence"):
        keys.extend(["source", "target", "effect", "p_values", "color_values"])
    if name == "plot_sankey":
        keys.append("via")
    if name in ("plot_manhattan", "plot_nested_circles"):
        keys.extend(["positions", "p_values"])
    if name in ("plot_network", "plot_polar_heatmap", "plot_upset", "plot_interaction_matrix", "plot_mosaic") and data is not None:
        if args or "values" in kw:
            raise ValueError("请只传入 data 或 values")
        args, data = (data,), None
    if data is not None:
        if name in ("plot_strip", "plot_raincloud") and not args and "groups" not in kw:
            from .tables import grouped

            args = (grouped(data, kw.pop("group"), kw.pop("value")),)
        if name in ("plot_bubble_matrix", "plot_ternary") and not args and not ("values" in kw or "parts" in kw):
            args = (data,)
        for k in keys:
            if isinstance(kw.get(k), str) and k in params.parameters.keys() | {"x", "y"}:
                if kw[k] not in data:
                    raise ParameterError(name, k, "data 中存在的列名", repr(kw[k]), f"选择列名 {list(data)}")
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
            raise ParameterTypeError(name, key, "该方法支持的参数名", repr(key), f"相近参数 {difflib.get_close_matches(key, allowed)}；查询 pf.schema({name!r}, compact=True)")
    try:
        bound = params.bind(None, *args, **kw).arguments
    except TypeError as e:
        bad = next((k for k in kw if k not in params.parameters), None)
        if bad:
            close = difflib.get_close_matches(bad, params.parameters)
            raise ParameterTypeError(name, bad, "该方法支持的参数名", repr(bad),
                                     f"相近参数 {close or '无'}；查询 pf.schema({name!r}, compact=True)",
                                     detail=str(e)) from e
        import re
        match = re.search(r"missing a required argument: ['\"]([^'\"]+)", str(e))
        missing = match.group(1) if match else None
        raise ParameterTypeError(name, missing or "arguments", "符合方法签名的必填及位置参数", str(e),
                                 f"查询 pf.schema({name!r}, compact=True)；仅传一次同义参数") from e
    if (
        "x" in bound
        and "y" in bound
        and name not in ADVANCED_METHODS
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
            raise ParameterError(name, "values, labels", "values 为 (系列数, 类别数)，labels 每列一个", f"values.shape={vals.shape}, len(labels)={len(bound['labels'])}", "若输入是类别×系列，请显式转置")
        if bound.get("series") is not None and len(bound["series"]) != len(vals):
            raise ParameterError(name, "series", f"{len(vals)} 个系列名称", f"{len(bound['series'])} 个", "使 series 与 values 的行数一致")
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
    if name == "plot_dual_axis" and bound.get("left_kind", "bar") not in ("bar", "line"):
        raise ValueError("left_kind 需要 bar 或 line")
    if name == "plot_map":
        from ..charts.spatial.map_inputs import validate_map

        validate_map(bound)
    validate_shapes(name, bound)
    if name in ADVANCED_METHODS:
        from importlib import import_module
        module = import_module(ADVANCED_METHODS[name]["module"], package=__package__)
        for key in ("line_width", "marker_size", "point_area", "max_point_area", "barb_length"):
            if key in bound:
                _finite_scalar(name, key, bound[key], low=0)
        if "alpha" in bound:
            _finite_scalar(name, "alpha", bound["alpha"], low=0, high=1)
        if "point_area" in bound and "max_point_area" in bound and bound["max_point_area"] < bound["point_area"]:
            raise ParameterError(name, "max_point_area, point_area", "max_point_area >= point_area", repr((bound["max_point_area"], bound["point_area"])), "保持最大标记面积不小于基础面积")
        module.validate_advanced(name, bound)
    for k in "xyz":
        axis = getattr(style, k)
        if axis.scale == "log" and k in bound and np.any(np.asarray(bound[k]) <= 0):
            raise ValueError(f"{k} 对数轴要求正值")
        if axis.labels is not None and (axis.ticks is None or len(axis.labels) != len(axis.ticks)):
            raise ValueError(f"{k} 刻度与标签数必须一致")
    return args, kw, bound


def _numeric(name, value, method="validation"):
    try:
        a = np.asarray(value, dtype=float)
    except (TypeError, ValueError) as e:
        raise ParameterError(method, name, "可转换为浮点的数值数组",
                             f"{type(value).__name__}，无法转换: {e}",
                             "核对数字列名、混合文本和缺失值") from e
    if not a.size:
        raise ParameterError(method, name, "非空数值数组", f"shape={a.shape}", "提供至少一项有效观测")
    bad = ~np.isfinite(a)
    if bad.any():
        raise ParameterError(method, name, "有限数值", f"shape={a.shape}；异常位置（从1计）{_examples(bad)}",
                             "检查缺失值、NaN 和无穷值；不要静默删除配对观测")
    return a


def _finite_scalar(method, key, value, *, low=None, high=None, inclusive=True):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real) or not np.isfinite(value):
        raise ParameterError(method, key, "有限数值标量", repr(value), "使用数字而非文本、数组或缺失值")
    if (low is not None and (value < low if inclusive else value <= low)) or (high is not None and (value > high if inclusive else value >= high)):
        expected = f"{'[' if inclusive else '('}{low if low is not None else '-∞'}, {high if high is not None else '∞'}{']' if inclusive else ')'}"
        raise ParameterError(method, key, expected, repr(value), "将该参数改为允许范围中的有限数值")
    return value


def validate_shapes(name, b):
    """Cheap structural checks only. Never transform or infer scientific data."""
    numeric = lambda key, value: _numeric(key, value, method=name)
    for key in ("cmap", "colormap"):
        val = b.get(key)
        if isinstance(val, str) and val not in colormaps:
            close = difflib.get_close_matches(val, list(colormaps), n=4)
            raise ParameterError(name, key, "Matplotlib 注册色带名称", repr(val),
                                 f"使用 {close or ['viridis', 'coolwarm', 'magma']}；也可传 Colormap 对象")

    if name in ("plot_network", "plot_polar_heatmap", "plot_manhattan", "plot_nested_circles",
                "plot_sankey", "plot_volcano", "plot_upset", "plot_shap_summary",
                "plot_interaction_matrix", "plot_dependence"):
        for key in ("line_width", "point_area", "max_point_area", "bar_width", "node_width", "effect_threshold"):
            if key in b:
                _finite_scalar(name, key, b[key], low=0, inclusive=False)
        _finite_scalar(name, "alpha", b.get("alpha", 1), low=0, high=1)
        if b.get("columns") is not None:
            size = np.shape(b["features"] if "features" in b else b["values"])
            if not size or np.shape(b["columns"]) != (size[-1],):
                raise ValueError("columns 必须与特征列数一致")
    if name in ("plot_network", "plot_interaction_matrix") and isinstance(b["values"], pd.DataFrame):
        if not b["values"].index.equals(b["values"].columns):
            raise ValueError("对称矩阵行列标签及顺序须一致")
    if name == "plot_network":
        a = numeric("values", b["values"])
        if a.ndim != 2 or a.shape[0] != a.shape[1] or not np.allclose(a, a.T):
            raise ValueError("values 需要对称方阵")
        for k in ("labels", "groups"):
            if b.get(k) is not None:
                columns(name, nodes=np.arange(len(a)), **{k:b[k]})
        if b.get("positions") is not None:
            if b.get("circular") or numeric("positions", b["positions"]).shape != (len(a), 2):
                raise ValueError("positions 须为 (P,2) 且不能与 circular 同用")
        _finite_scalar(name, "threshold", b.get("threshold", 0), low=0)
        from .edge_styles import edge_overrides
        edge_overrides(b["values"], b.get("labels"), b.get("edge_styles"))
    elif name == "plot_polar_heatmap":
        a = numeric("values", b["values"])
        if a.ndim != 2:
            raise ParameterError(name, "values", "二维矩阵 (行, 列)", f"shape={a.shape}", "每行一个圆环，每列一个扇区")
        _finite_scalar(name, "gap", b.get("gap", 48), low=0, high=360, inclusive=False)
        if b.get("rows") is not None and np.shape(b["rows"]) != (len(a),):
            raise ValueError("rows 应与矩阵行数一致")
        lower, upper = b.get("colorbar_min"), b.get("colorbar_max")
        if lower is not None:
            _finite_scalar(name, "colorbar_min", lower)
        if upper is not None:
            _finite_scalar(name, "colorbar_max", upper)
        actual_lo = float(a.min()) if lower is None else lower
        actual_hi = float(a.max()) if upper is None else upper
        # A constant dataset with no limits remains a valid plot.
        if (lower is not None or upper is not None) and actual_lo >= actual_hi:
            raise ParameterError(name, "colorbar_min, colorbar_max", "有效下限 < 有效上限（省略时取数据极值）",
                                 f"effective_min={actual_lo}, effective_max={actual_hi}; 数据范围 [{a.min()}, {a.max()}]",
                                 "显式设置两个相容的边界或让两者自动确定")
    elif name == "plot_nested_circles":
        columns(name, groups=b["groups"], labels=b["labels"], values=b["values"])
        vals = numeric("values", b["values"])
        if (vals <= 0).any():
            raise ParameterError(name, "values", "全部 > 0（圆面积）", f"非正值位置（从1计）{_examples(vals <= 0)}",
                                 "检查数值；零值应由研究者决定是否用其他图型表示")
    elif name == "plot_manhattan":
        columns(name, **{k:b[k] for k in ("groups", "positions", "p_values", "labels") if b.get(k) is not None})
        p = numeric("p_values", b["p_values"])
        _finite_scalar(name, "p_threshold", b.get("p_threshold", .05), low=0, high=1)
        if b.get("p_threshold", .05) == 0:
            raise ParameterError(name, "p_threshold", "0 < p_threshold <= 1", "0", "使用明确的正显著性阈值")
        bad = (p <= 0) | (p > 1)
        if bad.any():
            raise ParameterError(name, "p_values", "概率均在 (0,1]", f"异常位置（从1计）{_examples(bad)}",
                                 "检查输入是否已经做了 -log10 转换或出现数值下溢；不要编造概率")
        pos = numeric("positions", b["positions"])
        if (pos < 0).any():
            raise ParameterError(name, "positions", "非负区段内位置", f"负值位置（从1计）{_examples(pos < 0)}", "核对位置坐标及单位")
    elif name == "plot_sankey":
        stages = sankey_stages(b["source"], b["target"], b.get("via"))
        middle = {f"via[{i}]": col for i, col in enumerate(stages[1:-1])}
        columns(name, source=b["source"], **middle, target=b["target"], values=b["values"])
        w = numeric("values", b["values"])
        if (w <= 0).any() or not np.isfinite(w.sum()) or not 0 <= b.get("gap", 0) < 1:
            raise ValueError("values 必须为正且总量有限，gap 应在 [0,1)")
    elif name == "plot_volcano":
        columns(name, **{k:b[k] for k in ("effect", "p_values", "labels") if b.get(k) is not None})
        numeric("effect", b["effect"])
        p = numeric("p_values", b["p_values"])
        _finite_scalar(name, "p_threshold", b.get("p_threshold", .05), low=0, high=1)
        if b.get("p_threshold", .05) == 0:
            raise ParameterError(name, "p_threshold", "0 < p_threshold <= 1", "0", "使用明确的正显著性阈值")
        bad = (p <= 0) | (p > 1)
        if bad.any():
            raise ParameterError(name, "p_values", "概率均在 (0,1]", f"异常位置（从1计）{_examples(bad)}",
                                 "检查原始概率是否经过转换或数值下溢")
    elif name == "plot_upset":
        a = np.asarray(b["values"])
        if a.ndim != 2 or not a.size or not np.isin(a, (0, 1)).all():
            raise ValueError("values 需要非空 0/1 成员矩阵")
    elif name == "plot_dependence":
        columns(name, **{k:numeric(k,b[k]) for k in ("x","y","color_values") if b.get(k) is not None})
        bins = b.get("bins", 0)
        if not isinstance(bins, (int, np.integer)) or bins < 0 or bins == 1:
            raise ValueError("bins 需要 0 或至少 2 的整数")
    elif name == "plot_shap_summary":
        a = numeric("features", b["features"])
        s = numeric("shap_values", b["shap_values"])
        if a.ndim != 2 or a.shape != s.shape:
            raise ValueError("features 与 shap_values 须为同形二维矩阵")
        if all(isinstance(b[k], pd.DataFrame) for k in ("features", "shap_values")):
            if not all(getattr(b["features"], k).equals(getattr(b["shap_values"], k)) for k in ("index", "columns")):
                raise ValueError("两张表的行列标签及顺序必须一致")
    elif name == "plot_interaction_matrix":
        a = numeric("values", b["values"])
        if a.ndim not in (2,3) or a.shape[-1] < 2 or a.shape[-1] != a.shape[-2] or not np.allclose(a, a.swapaxes(-1,-2)):
            raise ValueError("values 应为对称 (P,P) 或 (N,P,P) 矩阵，P 至少为 2")
        if a.ndim == 2 and (a < 0).any():
            raise ValueError("汇总强度不能为负")
    elif name == "plot_mean_ci":
        columns(name, x=b["x"])
        a = numeric("samples", b["samples"])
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
                a = numeric(k, b[k])
                if a.shape not in ((), (n,), (2, n)) or np.any(a < 0):
                    raise ValueError(f"{k} 需要非负标量、({n},) 或 (2,{n})，收到 {a.shape}")
    elif name == "plot_ternary":
        a = numeric("parts", b["parts"])
        if a.ndim != 2 or a.shape[1] != 3 or np.any(a < 0) or np.any(a.sum(axis=1) <= 0):
            raise ValueError(f"parts 需要 N×3 非负数组且每行和大于零，收到 {a.shape}")
        if b.get("groups") is not None:
            columns(name, groups=b["groups"], parts=a[:, 0])
        divisions = b.get("divisions", 5)
        if not isinstance(divisions, (int, np.integer)) or divisions < 1:
            raise ValueError("divisions 必须是正整数")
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
    if isinstance(colors, (str, bytes)):
        raise ValueError("调色板需要颜色序列，而不是单个字符串")
    try:
        items = tuple(colors)
    except TypeError as exc:
        raise ValueError("调色板需要非空颜色序列") from exc
    if not items or not all(is_color_like(x) for x in items):
        raise ValueError("调色板不能为空，且每项须为有效颜色")
