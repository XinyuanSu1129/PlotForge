"""Stable, semantically conservative parameter names for Plotter and plot()."""
from inspect import signature
from functools import wraps
from numbers import Real

_AREA_METHODS = {
    "plot_regression", "plot_raincloud", "plot_strip", "plot_lollipop",
    "plot_dumbbell", "plot_bland_altman", "plot_residuals", "plot_ternary",
    "plot_scatter3d",
}
_DIAMETER_METHODS = {"plot_errorbar", "plot_forest", "plot_stem"}
_BAR_METHODS = {"plot_bars", "plot_grouped_bar", "plot_stacked_bar",
                "plot_pareto", "plot_waterfall", "plot_count", "plot_dual_axis"}
_COLORBAR_METHODS = {"plot_bubble_matrix", "plot_bubble", "plot_hexbin",
                    "plot_surface", "plot_contour", "plot_quiver", "plot_stream",
                    "plot_2d_histogram", "plot_ridge"}

# The preferred name, accepted historical spellings, and actual native destination.
# A method is only offered an alias when that parameter has the same meaning.
def aliases_for(method):
    name = method.__name__
    params = signature(method).parameters
    aliases = {}
    def add(canonical, native, *spellings):
        if native in params:
            for key in (canonical, *spellings):
                if key != native and key not in params:
                    aliases[key] = native
    add("line_width", "linewidth", "lw")
    add("line_width", "line_width", "linewidth", "lw")
    add("line_style", "linestyle", "ls")
    add("line_style", "line_style", "linestyle", "ls")
    add("colormap", "cmap")
    add("edge_color", "edgecolor")
    add("colorbar_min", "vmin")
    add("colorbar_max", "vmax")
    if name in {"plot_bubble", "plot_bubble_matrix"}:
        add("max_point_area", "max_area")
    if name == "plot_bubble":
        add("size_values", "size")
    if name in {"plot_bubble", "plot_scatter3d"}:
        add("color_values", "hue")
    add("figure_size", "width_height")
    if name in _COLORBAR_METHODS:
        add("colorbar_label", "bar_label")
    if name in _BAR_METHODS:
        add("bar_width", "width")
        add("bar_width", "bar_width", "width")
    if name == "plot_line":
        add("line_color", "line_color", "color")
        add("marker_size", "marker_size", "markersize", "ms")
    if name == "plot_scatter" or name == "agglomerative_clustering":
        add("point_area", "point_size", "s")
        add("marker", "point_style")
        add("point_color", "point_color", "color")
    if name in _AREA_METHODS:
        add("point_area", "size", "s", "point_size")
    if name in _DIAMETER_METHODS:
        add("marker_size", "size", "markersize", "ms")
    if name == "plot_qq":
        add("marker_size", "markersize", "ms")
        add("line_color", "color_line")
        add("point_color", "color_dot")
    if name == "plot_heatmap":
        add("show_values", "display_digit")
    if name in {"plot_bubble_matrix", "plot_correlation", "plot_contingency"}:
        add("show_values", "annotate")
    if name == "plot_precision_recall":
        add("y_true", "truth")
        add("y_score", "scores")
    if name in {"plot_mean_ci", "plot_regression"}:
        add("confidence_level", "confidence")
    return aliases


def normalize_keywords(method, kwargs):
    """Translate aliases once; reject duplicate spellings rather than silently override."""
    aliases = aliases_for(method)
    result = {}
    seen = {}
    for key, value in kwargs.items():
        native = aliases.get(key, key)
        if native in result:
            raise ValueError(f"{method.__name__}: {seen[native]} 与 {key} 重复指定同一参数 {native}")
        if key == "confidence_level" and native == "confidence":
            if not isinstance(value, Real) or not 0 < value < 1:
                raise ValueError("confidence_level 必须为 0–1 的比例，例如 0.95")
            if method.__name__ == "plot_regression":
                value *= 100
        result[native] = value
        seen[native] = key
    return result


def preferred_for(method):
    """Preferred spelling to native parameter. Includes identity for relevant native names."""
    aliases = aliases_for(method)
    params = signature(method).parameters
    out = {}
    for key in ("line_width", "line_style", "line_color", "point_color", "marker",
                "marker_size", "point_area", "bar_width", "colormap", "colorbar_label",
                "figure_size", "show_values", "confidence_level", "y_true", "y_score",
                "edge_color", "colorbar_min", "colorbar_max", "max_point_area", "size_values", "color_values"):
        if key in aliases:
            out[key] = aliases[key]
        elif key in params:
            out[key] = key
    return out


def translate_keywords(kwargs, aliases):
    """Translate equivalent names; reject ambiguity within a single argument group."""
    result, names = {}, {}
    for key, value in kwargs.items():
        dest = aliases.get(key, key)
        if dest in result:
            raise ValueError(f"{names[dest]} 与 {key} 重复指定同一参数 {dest}")
        result[dest], names[dest] = value, key
    return result


def keyword_aliases(**aliases):
    """Decorate a non-Plotter method without changing its native signature."""
    def outer(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            kw = translate_keywords(kwargs, aliases)
            return func(*args, **kw)
        return wrapper
    return outer
