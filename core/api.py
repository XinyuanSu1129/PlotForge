"""通用调用层。保留原方法签名和校验，所有分组都来自已有样式类。"""

from dataclasses import asdict, replace
from difflib import get_close_matches
from inspect import signature, Parameter
from collections.abc import Mapping
from numbers import Real
from math import isfinite
from ..styles.config import Style, GRADIENTS
from matplotlib.colors import is_color_like
from ..styles.themes import current_style, theme
from ..data.validation import prepare, palette
from ..data.errors import ParameterError, ParameterTypeError
from ..catalog import recommend

from ..data.naming import aliases_for, normalize_keywords, preferred_for


def resolve(method):
    """短名和完整名共用目录白名单，避免调用内部方法。"""
    names = recommend()
    if method in names:
        return method
    if "plot_" + method in names:
        return "plot_" + method
    raise KeyError(f"未知方法 {method}，相近方法 {get_close_matches('plot_' + method, names)}")


def _merge(base, values, group):
    fields = base.__dataclass_fields__
    for key in values:
        if key not in fields:
            raise ParameterTypeError("settings", f"{group}.{key}", f"{group} 支持的字段", repr(key), f"相近参数 {get_close_matches(key, fields)}；查 pf.parameters(method)['config']")
    return replace(base, **values)


def settings(*, preset=None, **groups):
    """合并局部覆盖。例 settings(x=dict(step=2), frame=dict(grid=False))。"""
    base = theme(preset) if isinstance(preset, str) else preset or current_style()
    if not isinstance(base, Style):
        raise ParameterTypeError("settings", "preset", "已知主题名或 Style", type(base).__name__, "选择有效主题，或使用 pf.settings()")
    for key, value in groups.items():
        if key in Style.__dataclass_fields__ and key not in ("title", "annotations"):
            obj = getattr(base, key)
            if isinstance(value, dict):
                groups[key] = _merge(obj, value, key)
            elif not isinstance(value, type(obj)):
                raise TypeError(f"{key} 需要字典或 {type(obj).__name__}")
    s = _merge(base, groups, "Style")
    try:
        palette(s.canvas.palette)
    except (ValueError, TypeError) as exc:
        raise ParameterError("settings", "canvas.palette", "非空有效颜色序列", repr(s.canvas.palette)[:160],
                             "例如 ['#197b88','#c15937']") from exc
    c = s.canvas
    if c.size is not None:
        try:
            size = tuple(c.size) if not isinstance(c.size, (str, bytes)) else ()
        except TypeError:
            size = ()
        if len(size) != 2 or not all(isinstance(v, Real) and not isinstance(v, bool) and isfinite(v) and v > 0 for v in size):
            raise ParameterError("settings", "canvas.size", "两个有限正数（宽、高，英寸）", repr(c.size), "例如 canvas={'size': (7,4)}")
    if isinstance(c.gradient, str) and c.gradient not in (*GRADIENTS, "auto"):
        raise ParameterError("settings", "canvas.gradient", f"auto、{tuple(GRADIENTS)} 或颜色序列", repr(c.gradient), "选用已有渐变名称或传入至少两个有效颜色")
    if c.gradient is not None and not isinstance(c.gradient, str):
        try:
            palette(c.gradient)
        except (ValueError, TypeError) as exc:
            raise ParameterError("settings", "canvas.gradient", "有效颜色序列", repr(c.gradient)[:160],
                                 "使用渐变主题名，或两个及以上色号") from exc
        if len(c.gradient) < 2:
            raise ParameterError("settings", "canvas.gradient", "至少两种颜色", repr(c.gradient), "例如 ('#dcece2', '#fafbf8')")
    if not is_color_like(c.face):
        raise ParameterError("settings", "canvas.face", "有效Matplotlib颜色", repr(c.face), "用十六进制色号如 #ffffff 或颜色名")
    if s.export.dpi is not None and (not isinstance(s.export.dpi, Real) or not isfinite(s.export.dpi) or s.export.dpi <= 0):
        raise ParameterError("settings", "export.dpi", "有限正数", repr(s.export.dpi), "例如 300 或 600")
    if not isinstance(s.canvas.opacity, Real) or not isfinite(s.canvas.opacity) or not 0 <= s.canvas.opacity <= 1:
        raise ParameterError("settings", "canvas.opacity", "0 到 1", repr(s.canvas.opacity), "例如 .8")
    if s.frame.direction not in ("in", "out", "inout"):
        raise ParameterError("settings", "frame.direction", "in/out/inout", repr(s.frame.direction), "向内刻度使用 in")
    for axis_name, axis in zip("xyz", (s.x, s.y, s.z)):
        if axis.step is not None and (
            not isinstance(axis.step, Real) or not isfinite(axis.step) or axis.step <= 0 or axis.ticks is not None or axis.scale not in (None, "linear")
        ):
            raise ParameterError("settings", axis_name+".step", "有限正数且只用于未指定 ticks 的线性轴",
                                 f"step={axis.step!r}, ticks指定={axis.ticks is not None}, scale={axis.scale!r}",
                                 "线性轴选择 step 或 ticks 之一；对数轴不要使用 step")
    return s


def parameters(method):
    """按组列出真实签名、附加选项及短名，避免推测参数。"""
    from ..catalog import describe
    from .. import Plotter

    name = resolve(method)
    card = describe(name)
    return dict(
        method=name,
        signature=card["signature"],
        arguments=card["parameters"],
        notes=card["parameter_notes"],
        options=card["keyword_options"],
        aliases=card["aliases"],
        style=aliases_for(getattr(Plotter, name)),
        preferred=card["preferred_parameters"],
        input_shapes=card["input_shapes"],
        protocol=card["protocol"],
        config={k: list(v) if isinstance(v, dict) else k for k, v in asdict(Style()).items()},
    )


def schema(method, *, compact=False):
    """JSON-ready contract for one method; compact omits legacy options and prose."""
    from ..catalog import describe

    contract = describe(method)["protocol"]
    if compact:
        params = {}
        for key, entry in contract["parameters"].items():
            if entry["kind"] == "legacy option":
                continue
            params[key] = {k: v for k, v in entry.items() if v is not None and v != [] and k != "description"}
        contract["parameters"] = params
    return contract


def defaults(method):
    """方法与当前样式的实际默认值。无默认值的必填项不包含在内。"""
    from .. import Plotter

    sig = signature(getattr(Plotter, resolve(method)))
    return dict(
        arguments={k: p.default for k, p in sig.parameters.items() if p.default is not Parameter.empty},
        config=asdict(current_style()),
    )


def _call(method, config, style, kwargs):
    from .. import Plotter

    name = resolve(method)
    if name == "change_imshow":
        raise ValueError("背景工具请直接调用 Plotter.change_imshow")
    if config is not None and not isinstance(config, (str, Style, Mapping)):
        raise ParameterTypeError(name, "config", "主题名、Style 或样式字典", type(config).__name__, "使用 pf.settings(...) 或字典")
    if style is not None and not isinstance(style, Mapping):
        raise ParameterTypeError(name, "style", "图型样式字典", type(style).__name__, "例如 {'line_width':2}")
    s = settings(preset=config) if isinstance(config, (str, Style)) else settings(**(config or {}))
    func = getattr(Plotter, name)
    aliases = aliases_for(func)
    valid = set(signature(func).parameters) - {"self", "kwargs"}
    merged = dict(kwargs)
    for k, v in (style or {}).items():
        key = aliases.get(k, k)
        if key not in valid:
            raise ParameterTypeError(name, f"style.{k}", "该方法支持的图型参数", repr(k), f"相近参数 {get_close_matches(k, valid | aliases.keys())}；通用画布、字体等放在 config")
        if k in merged:
            raise ParameterError(name, k, "同一参数只指定一次", "kwargs 和 style 中重复", "删除其中一个位置的重复参数")
        merged[k] = v
    merged = normalize_keywords(func, merged)
    kwargs.clear()
    kwargs.update(merged)
    for k in ("linewidth", "line_width", "marker_size", "point_size", "markersize"):
        if kwargs.get(k) is not None and isinstance(kwargs[k], (float, int)) and kwargs[k] < 0:
            raise ParameterError(name, k, "非负显示尺寸", repr(kwargs[k]), "设置合理的线宽或标记尺寸")
    if "result" in kwargs:
        raise TypeError("plot 固定返回 PlotResult")
    return name, s


def validate(method, /, *args, config=None, style=None, overlays=None, **kwargs):
    """仅运行公共校验，不建画布、不拟合。图型专用限制仍在实际绘制时检查。"""
    from .. import Plotter

    from .overlays import normalize_overlays
    normalize_overlays(overlays)
    name, s = _call(method, config, style, kwargs)
    _, _, bound = prepare(getattr(Plotter, name), args, kwargs, s)
    if "data_dic" in signature(getattr(Plotter, name)).parameters and not any(
        bound.get(k) is not None for k in ("data_dic", "data_df")
    ):
        raise ValueError("请提供数据表，折线和散点也接受 x、y")
    return True


def diagnose(method, /, *args, config=None, style=None, overlays=None, **kwargs):
    """非绘图预检：返回 JSON 可序列化报告，便于模型读取并修正。
    不猜测缺失科学数据、不执行拟合、不尝试自动修改。未知底层错误不虚构参数。
    """
    try:
        validate(method, *args, config=config, style=style, overlays=overlays, **kwargs)
    except (ParameterError, ParameterTypeError) as exc:
        return dict(ok=False, stage="preflight", error=exc.as_dict())
    except (ValueError, TypeError, KeyError, FileNotFoundError, ImportError) as exc:
        # Existing chart-specific ValueErrors often name their own parameters.
        # Recover only explicitly mentioned identifiers; never guess a culprit.
        import re
        import numpy as np
        from .. import Plotter
        message = str(exc)
        fields, expected, actual = [], {}, {}
        try:
            name = resolve(method)
            function = getattr(Plotter, name)
            sig = signature(function)
            contract = schema(name, compact=True)["parameters"]
            known = set(sig.parameters) | set(aliases_for(function))
            known.discard("self")
            known.discard("kwargs")
            tokens = re.findall(r"(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]*(?![A-Za-z0-9_])", message)
            fields = list(dict.fromkeys(k for k in tokens if k in known))
            supplied = {}
            try:
                supplied.update(sig.bind_partial(None, *args, **normalize_keywords(function, kwargs)).arguments)
            except (ValueError, TypeError):
                supplied.update(kwargs)
            for key in fields:
                native = aliases_for(function).get(key, key)
                info = contract.get(native, {})
                expected[key] = info.get("shape") or info.get("dimensions") or "见 schema 及原错误说明"
                if native in supplied or key in kwargs:
                    value = supplied.get(native, kwargs.get(key))
                    if isinstance(value, (str, int, float, bool)) or value is None:
                        actual[key] = repr(value)[:160]
                    else:
                        try:
                            actual[key] = f"{type(value).__name__}, shape={np.shape(value)}"
                        except (TypeError, ValueError):
                            actual[key] = type(value).__name__
        except (ValueError, TypeError, KeyError):
            name = str(method)
        return dict(ok=False, stage="preflight", error=dict(
            method=name, parameter=", ".join(fields) or None,
            expected=expected or None, actual=actual or None,
            suggestion=f"核对错误原文并查询 pf.schema({str(method)!r}, compact=True)；不要自动删除或编造真实数据",
            message=message, error_type=type(exc).__name__))
    return dict(ok=True, stage="preflight", method=resolve(method), error=None)


def plot(method, /, *args, config=None, style=None, overlays=None, **kwargs):
    """按目录短名绘制。config 管通用参数，style 管图型样式，其余参数按原方法传递。"""
    from .. import Plotter

    name, s = _call(method, config, style, kwargs)
    try:
        return getattr(Plotter(show=False, result="unified", style=s, overlays=overlays), name)(*args, **kwargs)
    except (ParameterError, ParameterTypeError):
        raise
    except (ValueError, TypeError) as exc:
        # Backend failures may not name one specific parameter. Preserve the cause,
        # and don't assign blame to a guessed argument.
        kind = ValueError if isinstance(exc, ValueError) else TypeError
        raise kind(f"{name}: {exc}；参阅 pf.schema({name!r}, compact=True) 核对参数及数据；如为第三方后端限制请保留完整 traceback") from exc


def line(x, y, **kwargs):
    """折线图。x 和 y 为等长序列或 data 中的两列名。"""
    return plot("line", x=x, y=y, **kwargs)


def scatter(x, y, **kwargs):
    """散点图。style 中 s 是点面积，单位 pt²。"""
    return plot("scatter", x=x, y=y, **kwargs)
