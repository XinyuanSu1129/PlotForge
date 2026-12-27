"""几何类型和附加能力均采用显式白名单。只在声明过的图型中匹配。"""

import ast
import inspect
import unicodedata
from functools import lru_cache
from ..data.validation import CURVE_OPTIONS
from ..data.naming import preferred_for, aliases_for
import re


def stable(value):
    return re.sub(r"<function ([^ ]+) at 0x[0-9a-fA-F]+>", r"\1", str(value))


from pathlib import Path
from .registry import CATALOG, _recommend
from dataclasses import asdict

_geometry = {
    "点": "network manhattan volcano dependence upset shap_summary interaction_matrix map scatter scatter3d strip scatter_category scatter_mark_index bubble bubble_matrix pca_analysis pca_loadings jointdistribution get_point_normal residuals bland_altman qq ternary",
    "线": "network map line area slope regression inset panels dual_axis step stem rolling errorbar mean_ci band stackarea trajectory3d density2d contour ecdf kde distribution ridge radar function roc_curve precision_recall dendrogram_clustering agglomerative_clustering",
    "面": "nested_circles polar_heatmap sankey area band mean_ci stackarea pie donut funnel radar density2d kde violin raincloud ridge distribution contour hexbin rose map",
    "柱": "upset bars grouped_bar stacked_bar histogram waterfall pareto count timeline rose",
    "矩阵": "network polar_heatmap shap_summary upset interaction_matrix heatmap correlation contingency confusion 2d_histogram bubble_matrix",
    "区间": "errorbar mean_ci band box forest dumbbell lollipop violin raincloud",
    "矢量": "stream quiver",
    "曲面": "surface wireframe",
    "辅助": "change_imshow find_most_color_pixel",
}
_extra = {
    "局部放大": "inset map",
    "地图投影": "map",
    "分级设色": "map",
    "地理图层": "map",
    "双轴": "dual_axis pareto",
    "分面": "panels",
    "峰值标注": "line scatter",
    "误差棒": "errorbar forest",
    "置信区间": "regression mean_ci",
    "回归": "regression",
    "色彩映射": "polar_heatmap shap_summary interaction_matrix dependence map heatmap bubble_matrix contour surface hexbin",
    "堆叠": "stackarea stacked_bar",
    "三维": "scatter3d trajectory3d surface wireframe",
}


def tags(method):
    from .advanced import METHODS as ADVANCED_METHODS
    if method in ADVANCED_METHODS:
        item = ADVANCED_METHODS[method]
        return item["geometry"].copy(), item["capabilities"].copy()
    k = method.removeprefix("plot_")
    geom = [g for g, v in _geometry.items() if k in v.split()]
    cap = [g for g, v in _extra.items() if k in v.split()]
    if method != "change_imshow":
        cap.append("标注")
    return geom or ["线"], cap


def recommend(
    data=None, *, variables=None, n=None, structure=None, purpose=None, roles=None, geometry=None, capabilities=()
):
    """组合筛选。多个能力须同时满足，空元组表示没有匹配。"""
    if variables is not None:
        if data is not None:
            raise ValueError("data 与 variables 只能选择一项")
        data = variables
    if isinstance(capabilities, str):
        capabilities = [capabilities]
    names = _recommend(data, n=n, structure=structure, purpose=purpose, roles=roles)
    return tuple(
        k for k in names if (not geometry or geometry in tags(k)[0]) and set(capabilities) <= set(tags(k)[1])
    )


def options(method, func):
    """只有请求完整方法卡时才检查源码，额外关键词来自显式读取的字段。"""
    if method in CURVE_OPTIONS:
        return CURVE_OPTIONS[method].copy()
    if not any(p.kind == p.VAR_KEYWORD for p in inspect.signature(func).parameters.values()):
        return []
    from textwrap import dedent

    nodes = ast.walk(ast.parse(dedent(inspect.getsource(func))))
    return sorted(
        {
            n.args[0].value
            for n in nodes
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr in ("get", "pop")
            and isinstance(n.func.value, ast.Name)
            and n.func.value.id == "kwargs"
            and n.args
            and isinstance(n.args[0], ast.Constant)
            and isinstance(n.args[0].value, str)
        }
    )


from .schema import SHAPES as INPUT_SHAPES, method_protocol


def script_title(code, *, method=False):
    """只读取文档字符串的首句，避免缺少分隔符时把脚本正文写入索引。"""
    doc = ast.get_docstring(ast.parse(code))
    if not doc:
        raise ValueError("示例需要以说明文档开头")
    title = doc.splitlines()[0].partition("。")[0]
    return title.partition("·")[0].strip() if method else title.strip()


def describe(method):
    """返回可直接序列化的调用卡片。方法签名和示例取自当前安装版本。"""
    from .. import Plotter

    from ..core.api import resolve

    method = resolve(method)
    f = inspect.unwrap(getattr(Plotter, method))
    root = Path(__file__).resolve().parents[1]
    example = Path("examples") / (method + ".py")
    code = (root / example).read_text()
    views = [asdict(c) for c in CATALOG if c.method == method]
    sig = inspect.signature(f)
    params = [
        dict(
            name=k,
            kind=p.kind.name,
            required=p.default is p.empty and p.kind != p.VAR_KEYWORD,
            default=None if p.default is p.empty else stable(repr(p.default)),
        )
        for k, p in sig.parameters.items()
        if k != "self"
    ]
    geometry, capabilities = tags(method)
    known_options = options(method, f)
    notes = dict(re.findall(r"^ +([a-zA-Z_]\w*)=.*? +# (.+)$", code, re.M))
    protocol = method_protocol(method, f, options=known_options, example=str(example), preview=f"examples/images/{method}.png", notes=notes)
    return dict(
        method=method,
        name_cn=script_title(code, method=True),
        views=views,
        geometry=geometry,
        capabilities=capabilities,
        signature=stable(sig),
        parameters=params,
        aliases=["data", "result"] + (["x", "y"] if method in ("plot_line", "plot_scatter") else [])
        if method != "change_imshow"
        else [],
        keyword_options=known_options,
        preferred_parameters=preferred_for(f),
        parameter_aliases=aliases_for(f),
        input_shapes=INPUT_SHAPES[method].copy(),
        protocol=protocol,
        result="已有坐标轴" if method == "change_imshow" else "plot 返回 PlotResult，统计量见 statistics",
        units="canvas.size 英寸，字号、线宽和文字偏移 pt，导出 dpi 为像素/英寸",
        parameter_notes=notes,
        help=inspect.getdoc(f),
        source=str(Path(inspect.getfile(f)).resolve().relative_to(root)),
        example=str(example),
        code=code,
        preview=f"examples/images/{method}.png",
        inputs="表格或 x/y"
        if method in ("plot_scatter", "plot_line")
        else "表格字典"
        if "data_dic" in sig.parameters
        else "参照签名与示例",
        limitations="辅助工具使用已有坐标轴"
        if method == "change_imshow"
        else "三维图标注使用 axes 或 figure 坐标"
        if "三维" in capabilities
        else "不自动聚合或推断观测关系，形状与单位见示例",
        similar=sorted(
            {
                v.method
                for v in CATALOG
                if v.method != method
                and any(v.purpose == r["purpose"] and v.variables == r["variables"] for r in views)
            }
        ),
    )


@lru_cache(maxsize=1)
def _index():
    """首次文本查询才读取精简索引，不在 import 时加载完整示例。"""
    import json

    return json.loads(Path(__file__).with_name("index.json").read_text())


def _normalize(text):
    return unicodedata.normalize("NFKC", text).strip().casefold()


def _english(text):
    stop = {"plot", "chart", "graph", "figure", "draw", "with", "and", "of", "the", "a", "to"}
    return set(re.findall(r"[a-z0-9]+", text)) - stop


def search(query="", *, variables=None, kind=None, group=None, **filters):
    """按数据结构和用途检索。kind 限定 plot 方法、example 脚本或 tool 工具，group 限定中文分类。"""
    if kind not in (None, "plot", "example", "tool"):
        raise ValueError("kind 应为 plot、example 或 tool")
    if isinstance(variables, str) and variables in ("I", "G", "S", "M"):
        if variables == "M":
            filters.setdefault("geometry", "矩阵")
        else:
            filters_group = {"I": "图像", "G": "说明图", "S": "三维渲染"}[variables]
            if filters:
                raise ValueError("图片、说明图与渲染示例不能按观测列筛选")
            if group is not None and group != filters_group:
                return ()
            return search(query, kind=kind, group=filters_group)
        variables = None
    if isinstance(variables, (list, tuple)):
        roles = {"X": "Q", "Y": "Q", "Z": "Q", "V": "Q", "U": "Q", "GROUP": "C", "TIME": "T"}
        variables = "".join(roles.get(k.upper(), k.upper()) for k in variables)
    names = set(recommend(variables, **filters)) if variables is not None or filters else None
    q = _normalize(query)
    words = _english(q)
    bigrams = set(re.findall("(?=([一-鿿]{2}))", q))
    scores = {}
    for name, entry in _index().items():
        if names is not None and name not in names:
            continue
        if (kind and entry["kind"] != kind) or (group and entry["group"] != group):
            continue
        if not q:
            scores[name] = 1
            continue
        title = _normalize(entry["title"])
        synonyms = _normalize(entry["synonyms"])
        terms = title + " " + synonyms + " " + name.replace("_", " ")
        content = terms + " " + _normalize(entry["keywords"])
        # 完整方法名优先于短名。完整图名优先于仅含同一片段的专用图型。
        score = 1000 * (name == q) + 900 * (name == "plot_" + q)
        score += 150 * (q == title or q in synonyms.split())
        score += 50 * (q in title or q in synonyms) + 12 * (q in content)
        score += 8 * len(words & _english(terms)) + 2 * len(words & _english(content))
        score += 3 * sum(w in terms for w in bigrams) + sum(w in content for w in bigrams)
        # 口语化请求可包含完整图名，例如“帮我画一张热图”。
        match = max((len(t) for t in [title, *synonyms.split()]
                     if len(t) >= 2 and t in q and re.search("[一-鿿]", t)), default=0)
        if score:
            scores[name] = score + 12 * match
    return tuple(sorted(scores, key=scores.get, reverse=True))


def example_paths(method):
    """返回可直接打开的脚本和样图绝对路径。"""
    from ..core.api import resolve

    item = _index()[method if method in _index() else resolve(method)]
    return {k: Path(__file__).resolve().parents[1] / item[k] for k in ("example", "preview")}


def example_info(method):
    """Example metadata including external dependencies and optional preview status."""
    from ..core.api import resolve
    name = method if method in _index() else resolve(method)
    item = _index()[name]
    paths = example_paths(name)
    components = []
    if item.get("components"):
        from .. import Drawing
        for key in item["components"]:
            method = getattr(Drawing, key)
            components.append(dict(method=f"Drawing.{key}", signature=stable(inspect.signature(method)),
                                   description=inspect.getdoc(method)))
    return dict(name=name, title=item["title"], kind=item["kind"], group=item["group"],
                plot_method=name if item["kind"] == "plot" else None,
                availability=item.get("availability", "bundled"),
                resource_env=item.get("resource_env"), public_alternative=item.get("public_alternative"),
                note=item.get("note"), components=components, guide=item.get("guide"),
                example=str(paths["example"]), preview=str(paths["preview"]),
                preview_available=paths["preview"].is_file())
