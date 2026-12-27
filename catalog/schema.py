"""Model-facing, JSON-ready method contracts, kept beside the live Python signatures.

Inputs are curated from the implementations and executable examples; native defaults
and explicitly read legacy options are extracted, never evaluated from source.
A protocol is documentation, not a promise of full runtime validation.
"""

import ast
import inspect
import re
from textwrap import dedent

from ..data.naming import aliases_for, preferred_for


# name: input shapes. N = observations, S = series, G = groups, P = features,
# R = matrix rows/repeats, C = matrix columns, K = classes/peaks.
SHAPES = {}


def _shapes(names, **shapes):
    for name in names.split():
        SHAPES[name] = shapes.copy()


_sh = _shapes
_sh("plot_manhattan", groups="(N,)", positions="(N,)", p_values="(N,)", labels="(N,) or None")
_sh("plot_polar_heatmap", values="(R,C)", rows="(R,) or None", columns="(C,) or None")
_sh("plot_nested_circles", groups="(N,)", labels="(N,)", values="(N,)")
_sh("plot_network", values="(P,P)", labels="(P,) or None", groups="(P,) or None", positions="(P,2) or None", edge_styles="list[{source,target,line_style?,line_color?,line_width?,alpha?}] or None")
_sh("plot_volcano", effect="(N,)", p_values="(N,)", labels="(N,) or None")
_sh("plot_upset", values="(N,P)", columns="(P,) or None")
_sh("plot_sankey", source="(N,)", target="(N,)", values="(N,)", via="(N,) or (S,N) or None")
_sh("plot_dependence", x="(N,)", y="(N,)", color_values="(N,) or None")
_sh("plot_interaction_matrix", values="(P,P) or (N,P,P)", columns="(P,) or None")
_sh("plot_shap_summary", features="(N,P)", shap_values="(N,P)", columns="(P,) or None")
_sh("plot_histogram plot_kde plot_ecdf", values="(N,)", weights="(N,) or None")
_sh("plot_distribution", data_dic="each DataFrame (N,1) numeric; optional category column removed")
_sh("plot_qq", data_dic="each DataFrame (N,P); one column selected by column_index")
_sh("plot_box plot_violin", data_dic="each DataFrame (N,G); column=group")
_sh("plot_rose", angles="(N,)", weights="(N,) or None")
_sh("plot_count", categories="(N,)", order="(G,) or None")
_sh("plot_contingency", first="(N,)", second="(N,)")
_sh("plot_confusion", y_true="(N,)", y_pred="(N,)", labels="(K,) or None")
_sh("plot_ridge", data_dic="DataFrame (N,2); first=value, second=category")
_sh("plot_raincloud plot_strip", groups="mapping[group, array(N_g,)]; group lengths may differ")
_sh("plot_bars", data_dic="each DataFrame (S,C); row=series, column=category")
_sh("plot_lollipop plot_pareto plot_donut plot_funnel", labels="(N,)", values="(N,)")
_sh("plot_pie", data_dic="each DataFrame (1,C) numeric; column=slice", labels="(C,) or None", explode="(C,) or None")
_sh("plot_waterfall", labels="(N,)", changes="(N,)")
_sh("plot_roc_curve", y_true="(N,)", y_score="(N,) binary or (N,K); columns ordered by classes", classes="(K,) or None")
_sh("plot_precision_recall", truth="(N,)", scores="(N,)")
_sh("plot_scatter plot_line", x="(N,)", y="(N,)", data_df="(N,P), P>=2; first=x, second=y", data_dic="mapping[title, DataFrame(N,P)], P>=2")
_sh("plot_2d_histogram", data_dic="each DataFrame (N,P), P>=2; first=x, second=y")
_sh("plot_hexbin", x="(N,)", y="(N,)", values="(N,) or None")
_sh("plot_density2d plot_regression plot_step plot_stem plot_rolling plot_area", x="(N,)", y="(N,)")
_sh("polynomial_fitting univariate_fitting get_peak find_data_peaks get_plateau", data_dic="DataFrame(s) (N,P), P>=2; first=x, second=y")
_sh("plot_bland_altman", first="(N,)", second="(N,); paired by row")
_sh("plot_residuals", observed="(N,)", predicted="(N,)")
_sh("plot_inset", x="(N,)", y="(N,)", xlim="(2,)", ylim="(2,)", bounds="(4,) left,bottom,width,height")
_sh("peak_deconvolution", data_dic="each DataFrame (N,P), P>=2; first=x, second=y", standard_dic="reference curves, mapping[title, DataFrame]", deconvolution="(K,) or None", area="(K,) when deconvolution supplied", high="(K,) when deconvolution supplied")
_sh("plot_mean_ci", x="(N,)", samples="(R,N), R>=2; row=replicate, column=x")
_sh("fitting_functional_after_fetching fitting_multiple_functional_after_fetching", data_dic="DataFrame(s) (R,N); row=replicate, column name=x numeric")
_sh("plot_errorbar", x="(N,)", y="(N,)", xerr="scalar | (N,) | (2,N); nonnegative", yerr="scalar | (N,) | (2,N); nonnegative")
_sh("plot_band", x="(N,)", y="(N,)", lower="(N,)", upper="(N,)", where="(N,) boolean mask or None")
_sh("plot_forest", labels="(N,)", estimate="(N,)", lower="(N,)", upper="(N,)")
_sh("plot_timeline", labels="(N,)", start="(N,)", end="(N,)", progress="(N,) or None")
_sh("plot_dumbbell plot_slope", labels="(N,)", before="(N,)", after="(N,)")
_sh("plot_scatter_category plot_scatter_mark_index plot_jointdistribution", data_dic="DataFrame(s) (N,P); numeric x,y plus category; optional index column")
_sh("plot_grouped_bar", labels="(N,)", values="(S,N); row=series, column=label", series="(S,) or None", errors="(S,N) | (S,2,N) | None")
_sh("plot_stacked_bar", labels="(N,)", values="(S,N); row=series, column=label", series="(S,) or None")
_sh("plot_bubble_matrix", values="(R,C); rows=R labels, columns=C labels", rows="(R,) or None", columns="(C,) or None")
_sh("plot_heatmap", data_dic="each DataFrame (R,C); row/column labels from index/columns")
_sh("plot_stackarea", x="(N,)", values="(S,N); row=series", labels="(S,) or None")
_sh("plot_panels", x="(N,)", values="(S,N); row=panel", titles="(S,) or None", errors="(S,N) | (S,2,N) | None")
_sh("fitting_multiple_functional fitting_multiple_according_model", data_dic="each DataFrame (S,N); row=curve; column=x numeric or specify x_list", x_list="(N,) or None", content_list="(S,) or None")
_sh("plot_bubble", x="(N,)", y="(N,)", size="(N,)", hue="(N,) or None", labels="(N,) or None")
_sh("plot_scatter3d", x="(N,)", y="(N,)", z="(N,)", hue="(N,) or None", size="scalar or (N,)")
_sh("plot_ternary", parts="(N,3); nonnegative, row sum>0", labels="(3,)", groups="(N,) or None")
_sh("plot_trajectory3d", x="(N,)", y="(N,)", z="(N,)")
_sh("plot_surface plot_contour plot_wireframe", x="(C,) or (R,C)", y="(R,) or (R,C)", z="(R,C); row=y, column=x")
_sh("plot_quiver plot_stream", x="(C,) or (R,C)", y="(R,) or (R,C)", u="(R,C); row=y, column=x", v="(R,C); row=y, column=x")
_sh("plot_dual_axis", x="(N,)", left="(N,)", right="(N,)", right_limits="(2,) or None")
_sh("plot_correlation", data="(N,P); row=observation, column=variable")
_sh("dendrogram_clustering", data_dic="single DataFrame (N,P); numeric observations, category excluded if present")
_sh("agglomerative_clustering", data_dic="single DataFrame (N,2) numeric x/y; category excluded if present")
_sh("pca_analysis pca_loadings", data_dic="single DataFrame (N,P+1); P>=2 numeric features plus category column")
_sh("plot_radar", labels="(N,)", series="mapping[series_name, array(N,)]")
_sh("plot_map", layers="nonempty list[map_layer]; see map_layer", clip="polygon path | GeoDataFrame | (N,2) lon/lat ring", inset="{lon_range, lat_range, bounds?: [left,bottom,width,height] in axes fractions}", map_tif="(R,C), north-to-south rows | GeoTIFF path | None", lon_range="(2,)", lat_range="(2,)")
_sh("plot_function", function="callable x vector -> y vector", x_range="(2,)")
_sh("calculate_std", interval_symmetric="(2,)", probability="scalar")
_sh("calculate_probability", mean="scalar", interval="(2,)", std="scalar")
_sh("get_point_normal", mean="scalar", std="scalar", number="scalar integer")
_sh("find_most_color_pixel", image_path="path or readable image byte stream")
_sh("change_imshow", background_color="colormap name or None", background_transparency="scalar or None", x_min="scalar or None", x_max="scalar or None", y_min="scalar or None", y_max="scalar or None")

# Method-level relationships are intentionally declarative: they are not a second validator.
# The enforcement tag describes the source of the guarantee, not a promise to validate all
# aspects of a statistical model or downstream renderer.
def _rule(expression, phase="backend"):
    return {"expression": expression, "enforced_by": phase}


_RULES = {}
def _rules(names, expression, phase="backend"):
    for n in names.split():
        _RULES.setdefault(n, []).append(_rule(expression, phase))


_rules("plot_shap_summary", "特征值与同形贡献矩阵", "preflight")
_rules("plot_interaction_matrix", "非负对称强度矩阵或逐样本对称交互张量", "preflight")
_rules("plot_dependence", "特征与贡献等长，可按另一特征着色", "preflight")
_rules("plot_sankey", "起点、各中间阶段、终点与正流量等长，每条路径对应一个权重", "preflight")
_rules("plot_upset", "每行一个对象，每列一个集合，取值 0 或 1", "preflight")
_rules("plot_volcano", "有符号效应量与 (0,1] 概率等长", "preflight")
_rules("plot_network", "对称邻接矩阵，正负权重分色", "preflight")
_rules("plot_nested_circles", "父类、子项和正值等长", "preflight")
_rules("plot_polar_heatmap", "每行一圈，每列一个扇区", "preflight")
_rules("plot_manhattan", "区段、非负位置、概率等长", "preflight")
_rules("plot_strip", "Use a mapping from group name to one-dimensional numeric observations; group lengths may differ.", "method/backend")
_rules("plot_dumbbell", "labels, before and after are equally long paired observations.", "preflight")
_rules("plot_jointdistribution", "Choose two data columns using x_input/y_input; category (when specified) names the grouping column.", "method/backend")
_rules("plot_scatter3d", "x, y and z are equally long nonempty 1D coordinates; size and hue if array align with observations.", "preflight")
_rules("plot_histogram", "Explicit bins must be increasing bin edges if an array; weights align with values.", "backend")
_rules("plot_count", "Pass individual categorical observations, not preaggregated counts; order defines display categories.", "scientific")
_rules("plot_box", "Columns are observed groups; use numeric measurements.", "backend")
_rules("plot_rose", "Angle units must match degrees; weights align with input angles.", "scientific/backend")
_rules("plot_bars", "custom_legend if supplied must match number of data rows.", "method")
_rules("plot_lollipop plot_waterfall", "Labels aligned with numeric observations; waterfall changes are signed increments.", "preflight/scientific")
_rules("plot_hexbin", "If values supplied, align one per x/y sample.", "backend")
_rules("plot_2d_histogram", "Table first two columns are paired numeric coordinates.", "backend")
_rules("plot_step plot_stem plot_area", "x/y align by observation, must be nonempty and equal length.", "preflight")
_rules("plot_rolling", "window counts observations (not time units); sort x and y together if a chronological rolling statistic is needed.", "scientific/backend")
_rules("plot_inset", "xlim and ylim specify a selected data region; bounds is relative axes rectangle.", "backend")
_rules("plot_dual_axis", "x, left, and right are aligned vectors; left and right retain independent units.", "preflight")
_rules("plot_bubble_matrix", "Optional row/column labels must agree with matrix dimensions.", "preflight")
_rules("plot_heatmap", "Table rows and columns are displayed as matrix; labels derive from the table.", "backend")
_rules("plot_line plot_scatter", "Supply paired x/y, one table, or a table dictionary; do not combine equivalent input forms.", "preflight")
_rules("plot_kde plot_density2d plot_raincloud plot_ridge plot_violin", "Density estimation needs enough nonconstant observations; singular covariance can fail.", "backend")
_rules("plot_ecdf", "weights >= 0 and sum(weights) > 0 when supplied.", "method")
_rules("plot_distribution", "Exactly 1 numeric column after removing category.", "method")
_rules("plot_qq", "0 <= column_index < number of columns.", "method")
_rules("plot_contingency plot_confusion plot_precision_recall plot_bland_altman plot_residuals", "Paired inputs must correspond by observation order, not independently sorted.")
_rules("plot_bland_altman", "N >= 2 and both measurement vectors same length.", "method")
_rules("plot_roc_curve", "K >= 2; classes unique and match y_true; score matrix columns must follow classes.", "method")
_rules("plot_precision_recall", "scores represent the specified positive class; include both classes for meaningful evaluation.", "scientific")
_rules("plot_donut plot_pie", "Values nonnegative with positive total; labels/explode correspond to slices.", "backend")
_rules("plot_pie", "Exactly one row per table; explode length equals slice count.", "method")
_rules("plot_pareto", "values >= 0 and sum(values) > 0.", "method")
_rules("plot_funnel", "First value positive; other values nonnegative.", "method")
_rules("plot_regression", "Fitting and bootstrap require adequate numeric observations; confidence in percent for native confidence.", "backend")
_rules("polynomial_fitting univariate_fitting fitting_functional_after_fetching", "Exactly one key-table pair.", "method")
_rules("univariate_fitting", "function_model is callable; first argument x, remaining fit parameters.", "method")
_rules("fitting_functional_after_fetching fitting_multiple_functional_after_fetching", "fetching_method is mean or median. Numeric column names become x values.", "method")
_rules("fitting_multiple_functional fitting_multiple_according_model", "x_list length equals number of columns, content_list length equals rows; otherwise numeric column names and original row index used.", "method")
_rules("peak_deconvolution", "When deconvolution supplied, deconvolution/area/high have equal length; high must be nonzero for area/high.", "method/backend")
_rules("get_peak find_data_peaks get_plateau", "Pass x in measurement order; sample spacing affects interpretation of distance/width.", "scientific")
_rules("plot_mean_ci", "samples rows are replicate observations (R>=2), each row aligned with x; confidence in (0,1).", "preflight")
_rules("plot_errorbar", "Errors are nonnegative magnitudes, asymmetric form ordered lower/upper, not absolute endpoints.", "preflight")
_rules("plot_band", "lower <= upper and both share x length.", "preflight")
_rules("plot_forest", "lower <= estimate <= upper; endpoints, not error magnitudes.", "backend")
_rules("plot_timeline", "end >= start; progress if supplied in [0,1].", "method")
_rules("plot_slope", "stages contains exactly two names.", "method")
_rules("plot_scatter_category plot_scatter_mark_index", "Specified category/index columns must exist; >=2 numeric x/y columns; colors match categories if specified.", "method")
_rules("plot_grouped_bar plot_stacked_bar plot_stackarea plot_panels", "Array rows correspond to series/panels; columns correspond to labels/x.", "preflight")
_rules("plot_stacked_bar plot_stackarea", "When normalize=True, values nonnegative and each column total positive.", "method")
_rules("plot_bubble", "size >= 0 and at least one positive value.", "method")
_rules("plot_ternary", "N×3 numeric, no negatives, each row sum > 0. Method normalizes each row.", "method/preflight")
_rules("plot_trajectory3d", "Retain original observation order to preserve path.", "scientific")
_rules("plot_surface plot_contour plot_wireframe plot_quiver plot_stream", "x and y either same-shape coordinate grids or 1D axes; field shape (len(y),len(x)).", "preflight")
_rules("plot_stream", "Coordinate axes must be strictly increasing/equally spaced for streamplot.", "backend")
_rules("plot_correlation", "Use numeric variables; missing pairs can be excluded per variable pair.", "method")
_rules("dendrogram_clustering agglomerative_clustering", "Use numeric features; Ward linkage requires Euclidean distance.", "backend")
_rules("pca_analysis pca_loadings", "Category column required; at least two usable numeric features and observations for PCA(n_components=2). Missing feature values replaced with zero by implementation.", "method/backend")
_rules("plot_radar", "Indicators should share consistent scale; series lengths match labels.", "scientific/backend")
_rules("plot_map", "lon_range and lat_range ascending; map_width > 0.", "method")
_rules("plot_map", "layers requires maps extra; map_tif ndarray with reinforce_rivers=False needs no GIS. Do not mix layers with legacy basemap flags.", "backend")
_rules("plot_function", "function and x_range needed; function callable on NumPy vector.", "method/backend")
_rules("calculate_std", "interval endpoints sum within 0.0001 of zero; probability should satisfy 0 < p < 1 for finite positive normal standard deviation.", "method/scientific")
_rules("calculate_probability", "Use std > 0 and ordered interval bounds for meaningful normally distributed probability.", "scientific")
_rules("get_point_normal", "std >= 0; number nonnegative integer.", "backend")
_rules("find_most_color_pixel", "Image must be readable by Pillow; relative path resolved by working directory.", "backend")
_rules("change_imshow", "Operates on current Matplotlib axes; direct Plotter method only, not pf.plot().", "method")


# Method-specific units: no attempt to equate similarly named but semantically different quantities.
_UNITS = {}
def _unit(names, **pairs):
    for n in names.split():
        _UNITS.setdefault(n, {}).update(pairs)

_unit("plot_upset plot_volcano plot_shap_summary plot_dependence", point_area="pt^2", line_width="pt")
_unit("plot_interaction_matrix", max_point_area="pt^2")
_unit("plot_sankey", gap="fraction of total flow height", node_width="fraction of horizontal span")
_unit("plot_dual_axis", line_width="pt", marker_size="pt")
_unit("plot_ternary", line_width="pt")
_unit("plot_manhattan plot_network", point_area="pt^2")
_unit("plot_polar_heatmap", gap="degree")
_unit("plot_rose", angles="degree if degrees=True; radian otherwise", gap="fraction of angular bin width")
_unit("plot_regression", confidence="percent")
_unit("plot_mean_ci", confidence="fraction")
_unit("plot_bubble", size="input data units (mapped to display area)", max_area="pt^2", hue="input data units")
_unit("plot_scatter3d", size="pt^2", elevation="degree", azimuth="degree")
_unit("plot_raincloud plot_strip plot_lollipop plot_dumbbell plot_bland_altman plot_residuals plot_regression plot_ternary", size="pt^2")
_unit("plot_stem plot_errorbar plot_forest", size="pt")
_unit("plot_donut", width="fraction of outer radius", pctdistance="radius fraction", labeldistance="radius fraction")
_unit("plot_count plot_pareto plot_waterfall plot_grouped_bar plot_stacked_bar plot_raincloud plot_violin", width="category spacing")
_unit("plot_bars plot_dual_axis", bar_width="x data coordinate units")
_unit("plot_funnel plot_timeline", height="category spacing")
_unit("plot_inset", bounds="axes fraction")
_unit("plot_quiver", width="axes width fraction (Matplotlib quiver default units)")
_unit("plot_kde", bandwidth="kernel bandwidth factor or rule", cut="kernel standard-deviation multiples")
_unit("plot_residuals", reference="residual data units")
_unit("plot_forest", reference="estimate data units")
_unit("plot_stream", density="relative seed density", arrowsize="relative arrow size")
_unit("plot_pareto", threshold="percent")
_unit("plot_rolling", spread="standard-deviation multiples", window="observation count", min_periods="observation count")
_unit("get_peak", x_threshold="sample fraction", y_threshold="relative amplitude fraction")
_unit("get_plateau", x_threshold="x data units", y_threshold="relative amplitude fraction")
_unit("find_data_peaks", distance="samples", width="samples", prominence="y data units", height="y data units", threshold="y data units")
_unit("plot_map", graticule="degree", lon_range="degree longitude", lat_range="degree latitude", map_width="inch")
_unit("calculate_std", probability="fraction", interval_symmetric="data units")
_unit("calculate_probability get_point_normal", mean="data units", std="data units")
_unit("calculate_probability", interval="data units")
_unit("plot_bland_altman", factor="standard-deviation multiples")
_unit("plot_scatter_category plot_scatter_mark_index pca_analysis", std="standard-deviation multiples")
_unit("plot_timeline", progress="fraction")
_unit("plot_errorbar", xerr="x data units", yerr="y data units")
_unit("plot_pie", explode="radius fraction")
_unit("plot_function", x_range="x data units")
_unit("plot_qq", column_index="zero-based column index")
_unit("plot_grouped_bar plot_panels", errors="y data units")
_unit("plot_bubble_matrix", max_area="pt^2")

_COMMON_UNITS = {
    "width_height": "inch", "dpi": "pixels/inch", "linewidth": "pt",
    "line_width": "pt", "tree_linewidth": "pt", "axes_linewidth": "pt",
    "elinewidth": "pt", "marker_size": "pt", "markersize": "pt",
    "marker_edge_width": "pt", "point_size": "pt^2", "max_area": "pt^2",
    "capsize": "pt", "capthick": "pt", "label_offset": "pt",
    "index_size": "pt", "alpha": "fraction", "fill_alpha": "fraction",
    "raw_alpha": "fraction", "band_alpha": "fraction",
    "background_transparency": "fraction", "margin_ratio": "fraction",
    "x_rotation": "degree", "y_rotation": "degree", "startangle": "degree",
    "azimuth": "degree", "elevation": "degree", "jitter": "category spacing",
    "stride": "grid samples", "marker_every": "sample interval",
    "label_every": "sample interval", "every": "sample interval",
}


def _default_record(value):
    """Native JSON literals when possible; structured references for callables/non-literals."""
    if value is inspect.Parameter.empty:
        return {"default_kind": "absent"}
    if value is None or isinstance(value, (bool, int, float, str)):
        return {"default_kind": "literal", "default": value}
    if isinstance(value, (tuple, list)):
        if all(_default_record(x)["default_kind"] == "literal" for x in value):
            return {"default_kind": "literal", "default": [_default_record(x)["default"] for x in value]}
    if callable(value):
        return {"default_kind": "callable", "default": getattr(value, "__module__", "") + "." + getattr(value, "__qualname__", getattr(value, "__name__", "?"))}
    # Not an input value: this is a descriptive representation only.
    return {"default_kind": "expression", "default": re.sub(r" at 0x[0-9a-fA-F]+", "", repr(value))}


def _option_defaults(func):
    """Extract explicit kwargs.get/pop defaults, not delegated backend keywords."""
    nodes = ast.walk(ast.parse(dedent(inspect.getsource(func))))
    found = {}
    for n in nodes:
        if (
            isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr in ("get", "pop") and isinstance(n.func.value, ast.Name)
            and n.func.value.id == "kwargs" and n.args and isinstance(n.args[0], ast.Constant)
            and isinstance(n.args[0].value, str)
        ):
            key = n.args[0].value
            if len(n.args) < 2:
                if n.func.attr == "get":
                    rec = _default_record(None)
                else:
                    rec = {"default_kind": "unverified"}
            else:
                try:
                    rec = _default_record(ast.literal_eval(n.args[1]))
                except (ValueError, TypeError, SyntaxError):
                    rec = {"default_kind": "expression", "default": ast.unparse(n.args[1])}
            if key in found and rec != found[key]:
                found[key] = {"default_kind": "conditional"}
            else:
                found[key] = rec
    return found


def _type(key, param, shape):
    if key == "data_dic":
        return "mapping[str, pandas.DataFrame]"
    if key == "data_df":
        return "pandas.DataFrame"
    if key in {"function", "function_model", "reduce"}:
        return "callable"
    if key == "image_path":
        return "path | binary IO"
    if key == "map_tif":
        return "numpy.ndarray | path | None"
    if key in {"groups", "standard_dic"} and not (shape and shape.startswith("(")):
        return "mapping"
    if shape and shape.startswith("("):
        return "array-like"
    if param is not None and param.annotation is not inspect.Parameter.empty:
        return inspect.formatannotation(param.annotation)
    if param is not None and param.default is not inspect.Parameter.empty and param.default is not None:
        v = param.default
        if isinstance(v, (bool, int, float, str, tuple, list)):
            return type(v).__name__
    if key in {"color", "colors", "cmap", "edgecolor", "line_color", "point_color"} or key.endswith("_color"):
        return "matplotlib color or palette/colormap as documented"
    return "unspecified; consult example or native documentation"


_COMMON_SHAPES = {
    "width_height": "(2,) width,height",
    "label_offset": "(2,) x,y",
    "range_": "(2,) lower,upper or None",
    "stages": "(2,)",
    "right_limits": "(2,) or None",
    "p0": "(K,) or None (K=number of fit parameters)",
}

def _dimensions(shape):
    """Named rank/size alternatives extracted from explicitly curated shape notation."""
    if not shape:
        return None
    result = []
    if re.search(r"\bscalar\b", shape):
        result.append([])
    for notation in re.findall(r"\(([A-Z0-9+_, ]+)\)", shape):
        dimensions = [d.strip() for d in notation.split(",") if d.strip()]
        if dimensions and all(re.fullmatch(r"[A-Z][A-Z0-9_]*(?:\+\d+)?|\d+", d) for d in dimensions):
            dims = [int(d) if d.isdigit() else d for d in dimensions]
            if dims not in result:
                result.append(dims)
    return result or None


def _parameter_rule(method, key, default):
    result = []
    if key in {"linewidth", "line_width", "marker_size", "point_size", "markersize"}:
        result.append({"kind": "range", "minimum": 0, "enforced_by": "preflight for numeric values"})
    if method == "plot_dual_axis" and key == "left_kind":
        result.append({"kind": "enum", "values": ["bar", "line"], "enforced_by": "preflight"})
    if method == "plot_mean_ci" and key == "confidence":
        result.append({"kind": "range", "exclusiveMinimum": 0, "exclusiveMaximum": 1, "enforced_by": "preflight"})
    if method in {"plot_histogram", "plot_stem"} and key == "orientation":
        result.append({"kind": "enum", "values": ["vertical", "horizontal"], "enforced_by": "backend"})
    if method == "plot_step" and key == "where":
        result.append({"kind": "enum", "values": ["pre", "post", "mid"], "enforced_by": "backend"})
    if method in {"fitting_functional_after_fetching", "fitting_multiple_functional_after_fetching"} and key == "fetching_method":
        result.append({"kind": "enum", "values": ["mean", "median"], "enforced_by": "method"})
    if method == "plot_contingency" and key == "normalize":
        result.append({"kind": "enum", "values": [False, "index", "columns", "all"], "enforced_by": "backend"})
    if method == "plot_confusion" and key == "normalize":
        result.append({"kind": "enum", "values": [None, "true", "pred", "all"], "enforced_by": "backend"})
    if method == "plot_timeline" and key == "progress":
        result.append({"kind": "element_range", "minimum": 0, "maximum": 1, "enforced_by": "method"})
    # The library has not established generic constraints for arbitrary backend kwargs.
    return result


def method_protocol(method, func, *, options, example, preview, notes=None):
    """Describe a single method without embedding its source or the full catalog."""
    sig = inspect.signature(func)
    aliases = aliases_for(func)
    preferred = preferred_for(func)
    shapes = SHAPES[method]  # A missing new method must be added explicitly, never guessed.
    option_defaults = _option_defaults(func) if options else {}
    doc = inspect.getdoc(func) or ""
    descriptions = dict(re.findall(r"^\s*:param ([a-zA-Z_]\w*):\s*(.+)$", doc, re.M))
    descriptions.update({k: v for k,v in (notes or {}).items() if k not in descriptions})
    parameters = {}
    all_params = [(k, p) for k, p in sig.parameters.items()
                  if k != "self" and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)]
    all_params.extend((k, None) for k in options if k not in sig.parameters)
    # x/y are virtual input names only for the line and scatter adapters.
    if method in {"plot_line", "plot_scatter"}:
        all_params.extend((k,None) for k in ("x","y"))
    for key, param in all_params:
        native = key
        display = next((a for a,n in preferred.items() if n == native), native)
        shape = shapes.get(key, _COMMON_SHAPES.get(key))
        rec = {
            "type": _type(key, param, shape),
            "required": bool(param is not None and param.default is param.empty),
            "preferred": display,
            "aliases": sorted(a for a,n in aliases.items() if n == native),
            "unit": _UNITS.get(method, {}).get(key, _COMMON_UNITS.get(key)),
            "shape": shape,
            "dimensions": _dimensions(shape),
        }
        if param is None:
            rec["kind"] = "adapter input" if key in ("x","y") and method in {"plot_line","plot_scatter"} else "legacy option"
            rec.update(option_defaults.get(key, {"default_kind": "absent" if rec["kind"] == "adapter input" else "unverified"}))
        else:
            rec["kind"] = param.kind.name
            rec.update(_default_record(param.default))
        if key in descriptions:
            rec["description"] = descriptions[key]
        rec["constraints"] = _parameter_rule(method, key, rec.get("default"))
        if method == "plot_regression" and key == "confidence":
            rec["preferred_value"] = {"unit":"fraction","default":0.95,"exclusiveMinimum":0,"exclusiveMaximum":1,"native_multiplier":100}
        if method == "plot_mean_ci" and key == "confidence":
            rec["preferred_value"] = {"unit":"fraction","default":0.95,"exclusiveMinimum":0,"exclusiveMaximum":1,"native_multiplier":1}
        parameters[native] = rec
    inputs = []
    if "data_dic" in sig.parameters:
        inputs = [
            {"parameters": ["data_dic"], "shape": shapes["data_dic"]},
            {"parameters": ["data"], "shape": shapes["data_dic"], "adapter": "DataFrame or table dictionary"},
        ]
        if method in {"plot_line","plot_scatter"}:
            inputs.extend([
                {"parameters":["x","y"],"shape":"two aligned vectors or two named columns when data=DataFrame"},
                {"parameters":["data_df"],"shape":shapes["data_df"]}
            ])
    elif method in {"plot_bubble_matrix","plot_ternary","plot_upset","plot_interaction_matrix","plot_network","plot_polar_heatmap"}:
        inputs = [
            {"parameters":["parts" if method=="plot_ternary" else "values"],"shape":"see data_shapes"},
            {"parameters":["data"],"shape":"DataFrame in matrix form; explicit labels via method parameters"},
        ]
    elif method == "plot_sankey":
        inputs = [
            {"parameters": ["source", "target", "values"], "shape": "aligned vectors, optional via stages (S,N)"},
            {"parameters": ["data", "source", "target", "values"],
             "shape": "named DataFrame columns, optional via column"},
        ]
    elif method in {"plot_raincloud","plot_strip"}:
        inputs = [
            {"parameters":["groups"],"shape":shapes["groups"]},
            {"parameters":["data","group","value"],"shape":"long-form DataFrame with two named columns"}
        ]
    else:
        inputs = [{"parameters":[k for k,p in parameters.items() if p["required"]],"shape":"see data_shapes"}]
    if method in ("plot_mosaic",):
        inputs = [{"parameters":["values"],"shape":shapes["values"]},
                  {"parameters":["data"],"shape":"DataFrame in matrix form; index and columns are labels"}]
    if method == "plot_function":
        inputs = [{"parameters":["function","x_range"],"shape":"callable plus (min,max) numeric range"}]
    extra = {}
    if method == "plot_map":
        from ..charts.spatial.map_inputs import FIELDS
        inputs = [
            {"parameters":["layers"],"shape":"nonempty list of layer objects; WGS84 lon_range/lat_range"},
            {"parameters":["map_tif"],"shape":"north-up array or legacy TIFF"},
            {"parameters":["map_path"],"shape":"legacy Natural Earth directory"},
        ]
        extra = {"map_layer":{"required":["source"],"fields":dict(FIELDS,kind=list(FIELDS["kind"])),
                 "guide":"docs/MAPS.md","example":"examples/recipes/map_overlay.py"}}
    return {
        **extra,
        "schema_version": 1,
        "method": method,
        "call": "Plotter.change_imshow(...) on current axes" if method == "change_imshow" else "pf.plot(method, ...)",
        "overlay_api": None if method == "change_imshow" else {
            "keyword": "overlays", "schema": "pf.overlay_schema()", "guide": "docs/OVERLAYS.md",
            "note": "Optional for methods producing figures; 2D layers, validated at render for panel/coordinate requirements",
        },
        "example": example,
        "preview": preview,
        "data_shapes": shapes.copy(),
        "input_alternatives": inputs,
        "additional_required": (["function_model"] if method == "univariate_fitting" else []),
        "parameters": parameters,
        "constraints": _RULES.get(method, []),
        "dimension_symbols": {"N":"observations or x positions","S":"series","R":"rows or replicates","C":"matrix columns","P":"variables","G":"groups","K":"classes or fit/peak parameters; see shape"},
        "backend_keywords": ("Legacy **kwargs may be interpreted by downstream renderer; only listed names have library metadata."
                             if any(p.kind == p.VAR_KEYWORD for p in sig.parameters.values()) else None),
        "notes": "Type reflects a declared annotation, data shape, or default type (not an exhaustive accepted-type list). Required reflects Python signature; input_alternatives describe required data routes. Null unit means not applicable or not established; unverified/conditional defaults are not guessed. Preflight is structural, not proof of statistical suitability.",
    }

# Complete machine-readable array contracts and scientific boundaries for the expansion.
from .advanced import METHODS as ADVANCED_METHODS
for _name, _meta in ADVANCED_METHODS.items():
    SHAPES[_name] = _meta["shapes"].copy()
    _RULES[_name] = [_rule(expression, phase) for expression, phase in _meta["rules"]]
    _UNITS[_name] = _meta["units"].copy()
