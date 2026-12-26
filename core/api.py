"""通用调用层。保留原方法签名和校验，所有分组都来自已有样式类。"""

from dataclasses import asdict, replace
from difflib import get_close_matches
from inspect import signature, Parameter
from ..styles.config import Style, GRADIENTS
from matplotlib.colors import is_color_like
from ..styles.themes import current_style, theme
from ..data.validation import prepare, palette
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
            raise TypeError(f"{group} 未知参数 {key}，相近参数 {get_close_matches(key, fields)}")
    return replace(base, **values)


def settings(*, preset=None, **groups):
    """合并局部覆盖。例 settings(x=dict(step=2), frame=dict(grid=False))。"""
    base = theme(preset) if isinstance(preset, str) else preset or current_style()
    if not isinstance(base, Style):
        raise TypeError("preset 需要主题名或 Style")
    for key, value in groups.items():
        if key in Style.__dataclass_fields__ and key not in ("title", "annotations"):
            obj = getattr(base, key)
            if isinstance(value, dict):
                groups[key] = _merge(obj, value, key)
            elif not isinstance(value, type(obj)):
                raise TypeError(f"{key} 需要字典或 {type(obj).__name__}")
    s = _merge(base, groups, "Style")
    palette(s.canvas.palette)
    c = s.canvas
    if c.size is not None and (len(c.size) != 2 or min(c.size) <= 0):
        raise ValueError("canvas.size 需要正的英寸宽、高")
    if isinstance(c.gradient, str) and c.gradient not in (*GRADIENTS, "auto"):
        raise ValueError(f"未知渐变 {c.gradient}，可用 auto、{tuple(GRADIENTS)}")
    if c.gradient is not None and not isinstance(c.gradient, str):
        palette(c.gradient)
        if len(c.gradient) < 2:
            raise ValueError("渐变至少需要两种颜色")
    if not is_color_like(c.face):
        raise ValueError("canvas.face 需要有效颜色")
    if s.export.dpi is not None and s.export.dpi <= 0:
        raise ValueError("dpi 需为正")
    if not 0 <= s.canvas.opacity <= 1 or s.frame.direction not in ("in", "out", "inout"):
        raise ValueError("opacity 须在 0 到 1 之间，direction 为 in/out/inout")
    for axis in (s.x, s.y, s.z):
        if axis.step is not None and (
            axis.step <= 0 or axis.ticks is not None or axis.scale not in (None, "linear")
        ):
            raise ValueError("step 应为正数，仅用于未指定 ticks 的线性轴")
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
    s = settings(preset=config) if isinstance(config, (str, Style)) else settings(**(config or {}))
    func = getattr(Plotter, name)
    aliases = aliases_for(func)
    valid = set(signature(func).parameters) - {"self", "kwargs"}
    merged = dict(kwargs)
    for k, v in (style or {}).items():
        key = aliases.get(k, k)
        if key not in valid:
            raise TypeError(f"{name} 未知样式 {k}，相近参数 {get_close_matches(k, valid | aliases.keys())}")
        if k in merged:
            raise ValueError(f"{k} 重复指定")
        merged[k] = v
    merged = normalize_keywords(func, merged)
    kwargs.clear()
    kwargs.update(merged)
    for k in ("linewidth", "line_width", "marker_size", "point_size", "markersize"):
        if kwargs.get(k) is not None and isinstance(kwargs[k], (float, int)) and kwargs[k] < 0:
            raise ValueError(f"{k} 不能为负")
    if "result" in kwargs:
        raise TypeError("plot 固定返回 PlotResult")
    return name, s


def validate(method, /, *args, config=None, style=None, **kwargs):
    """仅运行公共校验，不建画布、不拟合。图型专用限制仍在实际绘制时检查。"""
    from .. import Plotter

    name, s = _call(method, config, style, kwargs)
    _, _, bound = prepare(getattr(Plotter, name), args, kwargs, s)
    if "data_dic" in signature(getattr(Plotter, name)).parameters and not any(
        bound.get(k) is not None for k in ("data_dic", "data_df")
    ):
        raise ValueError("请提供数据表，折线和散点也接受 x、y")
    return True


def plot(method, /, *args, config=None, style=None, **kwargs):
    """按目录短名绘制。config 管通用参数，style 管图型样式，其余参数按原方法传递。"""
    from .. import Plotter

    name, s = _call(method, config, style, kwargs)
    return getattr(Plotter(show=False, result="unified", style=s), name)(*args, **kwargs)


def line(x, y, **kwargs):
    """折线图。x 和 y 为等长序列或 data 中的两列名。"""
    return plot("line", x=x, y=y, **kwargs)


def scatter(x, y, **kwargs):
    """散点图。style 中 s 是点面积，单位 pt²。"""
    return plot("scatter", x=x, y=y, **kwargs)
