"""材料、考古及地质专项图。科学边界、坐标和量纲须由原始数据明确给出。"""

from collections import defaultdict
from collections.abc import Mapping
from itertools import product
from numbers import Real
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgba
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.path import Path as MplPath
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from ...core.base import PlotBase, drawing
from ...data.errors import ParameterError


def _err(method, key, expected, actual, suggestion):
    raise ParameterError(method, key, expected, str(actual)[:180], suggestion)


def _array(method, key, value, ndim=None, tail=None, allow_nan=False):
    if np.ma.isMaskedArray(value) and np.ma.getmaskarray(value).any():
        _err(method, key, "无隐式屏蔽值的数值数组", "存在 masked 值", "显式处理缺测；蛛网图可使用 below_detection")
    try:
        a = np.asarray(value, dtype=float)
    except (TypeError, ValueError):
        _err(method, key, "数值数组", repr(value), "核对数据类型和维度，不自动填补")
    if not a.size or (ndim is not None and a.ndim != ndim) or (tail is not None and a.shape[-1] != tail):
        _err(method, key, f"非空数组；维数 {ndim}，末维 {tail}", f"shape={a.shape}", "查看此方法参数协议并核对数据形状")
    if np.any(np.isinf(a)) or (not allow_nan and np.any(np.isnan(a))):
        _err(method, key, "有限值", "存在 NaN 或 Inf", "显式处理缺失值，不填造观测")
    return a


def _scalar(method, key, value, low=None, high=None, *, strict=False):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real):
        _err(method, key, "有限标量", repr(value), "传入一个实数")
    try:
        n = float(value)
    except (TypeError, ValueError):
        _err(method, key, "有限标量", repr(value), "传入一个实数")
    if not np.isfinite(n) or (low is not None and (n <= low if strict else n < low)) or (high is not None and n > high):
        _err(method, key, f"{'大于' if strict else '至少'} {low}，至多 {high} 的有限值", n, "选择有效范围")
    return n


def _names(method, key, value, count=None, *, unique=False, empty=False):
    if isinstance(value, (str, bytes, Mapping)):
        _err(method, key, "名称序列", type(value).__name__, "传入列表，例如 ['A','B']")
    try:
        raw = tuple(value)
        missing_positions = [i+1 for i,v in enumerate(raw) if not np.isscalar(v) or pd.isna(v)]
        items = tuple(str(v) for v in raw)
    except TypeError:
        _err(method, key, "名称序列", type(value).__name__, "传入列表")
    if missing_positions:
        _err(method, key, "非缺失的标量名称序列", f"异常位置（从1计）{missing_positions[:5]}", "为每个观测提供明确名称，不要将缺失值变成名称")
    if (not empty and not items) or any(not i.strip() for i in items) or (count is not None and len(items) != count):
        _err(method, key, f"非空名称；数量 {count if count is not None else '按数据'}", items, "使名称与相应数据对应")
    if unique and len(items) != len(set(items)):
        _err(method, key, "各名称不重复", items, "区分同名类别或单元")
    return items


def _xy(method, x, y, *, chromatic=False):
    a = _array(method, "x", x, 1)
    b = _array(method, "y", y, 1)
    if len(a) != len(b):
        _err(method, "x, y", "成对等长", f"{a.shape}, {b.shape}", "核对观测对应关系")
    if chromatic and (np.any(a < 0) or np.any(b < 0) or np.any(a + b > 1 + 1e-9)):
        _err(method, "x, y", "CIE 色度坐标 x>=0, y>=0, x+y<=1", "超出色度单纯形", "输入已计算的 xy，不要使用 RGB 或 xyY 的 Y")
    return a, b


def _locus(method, value):
    if value is None:
        # The unchanged source table is packaged independently. CIE, 2019, CC BY-SA 4.0.
        path = Path(__file__).resolve().parents[2] / "examples" / "data" / "cie_cc_1931_2deg.csv"
        if not path.is_file():
            _err(method, "spectral_locus", "CIE 1931 2度观察者光谱轨迹", "未找到内置 CIE 表",
                 "从 https://doi.org/10.25039/CIE.DS.mifmy4x4 获取表格，或传入 (波长,x,y) 数组")
        value = np.loadtxt(path, delimiter=",")
    a = _array(method, "spectral_locus", value, 2)
    if a.shape[0] < 3 or a.shape[1] not in (3, 4) or np.any(np.diff(a[:, 0]) <= 0):
        _err(method, "spectral_locus", "(K>=3,3或4)，波长(nm)严格递增", a.shape, "依次传 [λ,x,y] 或 [λ,x,y,z]")
    _xy(method, a[:, 1], a[:, 2], chromatic=True)
    return a[:, :3]


def _harris(method, b):
    younger = _names(method, "younger", b["younger"], empty=True)
    older = _names(method, "older", b["older"], len(younger), empty=True)
    nodes = tuple(dict.fromkeys(younger + older)) if b.get("nodes") is None else _names(method, "nodes", b["nodes"], unique=True)
    if not nodes or not (set(younger) | set(older)) <= set(nodes):
        _err(method, "nodes", "覆盖所有地层关系的非空唯一节点", nodes, "加入每个 younger/older 地层单位")
    edges = tuple(dict.fromkeys(zip(younger, older)))
    down, up = defaultdict(set), defaultdict(set)
    for a, c in edges:
        if a == c:
            _err(method, "younger, older", "不同地层单位", a, "排除自环")
        down[a].add(c)
        up[c].add(a)
    rank, pending = {}, set(nodes)
    while pending:
        ready = [n for n in nodes if n in pending and down[n] <= rank.keys()]
        if not ready:
            _err(method, "younger, older", "无环先后关系 DAG", sorted(pending), "核对叠压记录，不能同时推导 A 早于 A")
        for n in ready:
            rank[n] = max((rank[q] + 1 for q in down[n]), default=0)
            pending.remove(n)
    if b.get("node_groups") is not None and (not isinstance(b["node_groups"], Mapping) or set(b["node_groups"]) - set(nodes)):
        _err(method, "node_groups", "节点名称到组名的映射", repr(b["node_groups"]), "使用已存在的地层节点")
    if b.get("transitive_reduction", True):
        kept = []
        for a, c in edges:
            seen, todo = set(), list(down[a] - {c})
            while todo:
                q = todo.pop()
                if q not in seen:
                    seen.add(q)
                    todo.extend(down[q] - seen)
            if c not in seen:
                kept.append((a, c))
        edges = tuple(kept)
    return nodes, edges, rank


def _spider(method, b):
    elements = _names(method, "elements", b["elements"], unique=True)
    v = _array(method, "values", b["values"], allow_nan=True)
    if v.ndim == 1:
        v = v[None, :]
    if v.ndim != 2 or v.shape[1] != len(elements):
        _err(method, "values", f"(系列数,{len(elements)})，每行一个样本", v.shape, "显式调整元素顺序或转置")
    ref = b["reference"]
    if isinstance(ref, Mapping):
        missing = set(elements) - ref.keys()
        if missing:
            _err(method, "reference", "所有元素均有参考值", sorted(missing), "补入同量纲且来源明确的参考浓度")
        ref = [ref[e] for e in elements]
    ref = _array(method, "reference", ref, 1)
    if ref.shape != (len(elements),) or np.any(ref <= 0):
        _err(method, "reference", f"{len(elements)} 个有限正值", ref.shape, "参考浓度必须使用与样品一致的单位")
    mask = b.get("below_detection")
    if mask is None:
        mask = np.zeros(v.shape, dtype=bool)
    else:
        mask = np.asarray(mask)
        if mask.ndim == 1 and v.shape[0] == 1:
            mask = mask[None, :]
        if mask.shape != v.shape or mask.dtype.kind != "b":
            _err(method, "below_detection", f"与 values 同形 {v.shape} 的布尔矩阵", mask.shape, "True 标记低于检测限（不自动替代）")
    if np.any((v <= 0) & ~mask) or np.any(np.isnan(v) & ~mask):
        _err(method, "values, below_detection", "未屏蔽值为有限正浓度", "存在未屏蔽的非正值或 NaN", "显示检测限或用布尔掩码明确中断曲线")
    if b.get("labels") is not None:
        _names(method, "labels", b["labels"], len(v))
    ratio = v / ref
    ratio[mask] = np.nan
    if not np.any(np.isfinite(ratio)):
        _err(method, "values", "至少一个可绘制浓度值", "全被屏蔽", "检查检测限")
    return elements, ratio


def _classification(method, b):
    x, y = _xy(method, b["x"], b["y"])
    regions = b["regions"]
    if not isinstance(regions, Mapping) or not regions:
        _err(method, "regions", "非空 {分区名: (K,2) 多边形顶点} 映射", type(regions).__name__, "提供有明确出处的分类方案边界")
    if not isinstance(b["scheme"], str) or not b["scheme"].strip():
        _err(method, "scheme", "明确分类方案 / 数据来源名称", repr(b["scheme"]), "例如具体标准编号；示意边界必须注明")
    normalized = {}
    for label, coords in regions.items():
        a = _array(method, f"regions[{label}]", coords, 2, 2)
        if len(a) < 3 or np.linalg.matrix_rank(a - a.mean(axis=0)) < 2:
            _err(method, f"regions[{label}]", "至少3个不共线顶点", a.shape, "传入有效多边形")
        normalized[str(label)] = a
    if b.get("groups") is not None:
        _names(method, "groups", b["groups"], len(x))
    return x, y, normalized


def _stereo(method, b):
    strike = _array(method, "strike", b["strike"], 1)
    dip = _array(method, "dip", b["dip"], 1)
    if strike.shape != dip.shape or np.any((strike < 0) | (strike >= 360)) or np.any((dip < 0) | (dip > 90)):
        _err(method, "strike, dip", "等长；右手规则走向 [0,360)，倾角 [0,90] 度", f"{strike.shape}, {dip.shape}", "统一产状约定，倾向为 strike+90°")
    if b.get("projection", "equal_area") not in ("equal_area", "equal_angle"):
        _err(method, "projection", "equal_area 或 equal_angle", b.get("projection"), "选择 Schmidt 或 Wulff 投影")
    band = _scalar(method, "bandwidth", b.get("bandwidth", 15), 0, 90, strict=True)
    if band < 1:
        _err(method, "bandwidth", "1 至 90 度", band, "极小核宽易产生数值下溢")
    levels = b.get("levels", 8)
    if isinstance(levels, (bool, np.bool_)) or not isinstance(levels, (int, np.integer)) or not 3 <= levels <= 100:
        _err(method, "levels", "3 至 100 的整数", levels, "选择合理的等值区间数")
    return strike, dip


def _colors(method, colors, n):
    if isinstance(colors, str):
        _err(method, "colors", f"{n} 个有效颜色", colors, "按点或面提供颜色数组")
    try:
        rgba = np.array([to_rgba(c) for c in colors])
    except (ValueError, TypeError):
        _err(method, "colors", f"{n} 个 Matplotlib 颜色，RGB(A) 分量 0–1 或色号", repr(colors), "核对外部色键")
    if rgba.shape != (n, 4):
        _err(method, "colors", f"{n} 个颜色", rgba.shape, "颜色数与点/面数量一致")
    return rgba


def _indices(method, key, value, count, *, fixed=None, min_vertices=2):
    try:
        seq = list(value)
    except TypeError:
        _err(method, key, "顶点索引序列", repr(value), "用从 0 开始的整数索引")
    res = []
    for face in seq:
        try:
            a = np.asarray(face)
            good = a.ndim == 1 and a.dtype.kind in "iu" and len(a) >= min_vertices and (fixed is None or len(a) == fixed)
            good = good and len(set(map(int, a))) == len(a) and np.all((a >= 0) & (a < count))
        except (TypeError, ValueError):
            good = False
        if not good:
            _err(method, key, f"互异整数顶点索引，0..{count-1}，每项 {fixed or f'>={min_vertices}'} 个", repr(face), "核对顶点顺序及0基索引")
        res.append(a)
    if not res:
        _err(method, key, "至少一个索引单元", "空", "指定面片或连边")
    return res


def _ipf(method, b):
    x, y = _xy(method, b["x"], b["y"])
    if not isinstance(b["symmetry"], str) or not b["symmetry"].strip():
        _err(method, "symmetry", "明确外部晶体取向计算采用的对称性", repr(b["symmetry"]), "例如 m-3m；本函数不计算对称约化")
    triangles = None if b.get("triangles") is None else _indices(method, "triangles", b["triangles"], len(x), fixed=3, min_vertices=3)
    rgba = _colors(method, b["colors"], len(x) if triangles is None else len(triangles))
    boundary = b.get("boundary")
    if boundary is not None:
        boundary = _array(method, "boundary", boundary, 2, 2)
        if len(boundary) < 3 or np.linalg.matrix_rank(boundary - boundary.mean(axis=0)) < 2:
            _err(method, "boundary", "至少3个不共线的基本区边界顶点", boundary.shape, "提供外部计算的基本区")
    if b.get("vertex_labels") is not None:
        v = b["vertex_labels"]
        if not isinstance(v, Mapping) or any(not isinstance(k, (int, np.integer)) or not 0 <= k < len(x) for k in v):
            _err(method, "vertex_labels", "点索引（从0起）到晶向标签的映射", repr(v), "仅标注已知晶向位置")
    return x, y, triangles, rgba, boundary


def _crystal(method, b):
    cell = _array(method, "cell", b["cell"], 2, 3)
    if cell.shape != (3, 3) or np.linalg.matrix_rank(cell) != 3:
        _err(method, "cell", "3×3 非奇异晶胞矢量矩阵，每行一条基矢", cell.shape, "核对 a、b、c 矢量及长度单位")
    frac = _array(method, "fractional", b["fractional"], 2, 3)
    if np.any((frac < 0) | (frac >= 1)):
        _err(method, "fractional", "分数坐标在半开区间 [0,1)", "超出区间", "按实际周期性折回晶胞并移除重复原子")
    species = _names(method, "species", b["species"], len(frac))
    if len(np.unique(frac, axis=0)) != len(frac):
        _err(method, "fractional", "唯一分数坐标，不重复周期等价点", "重复位置", "用于示意占位无序时先选择明确结构")
    repeats = np.asarray(b.get("repeats", (1, 1, 1)))
    if repeats.shape != (3,) or repeats.dtype.kind not in "iu" or np.any(repeats < 1) or np.prod(repeats, dtype=float) * len(frac) > 10000:
        _err(method, "repeats", "三个正整数，展开后≤10000原子", repeats, "缩小周期复制次数")
    bonds = None if b.get("bonds") is None else _indices(method, "bonds", b["bonds"], len(frac), fixed=2)
    radii = b.get("radii")
    if radii is not None:
        if not isinstance(radii, Mapping) or not set(species) <= radii.keys() or np.prod(repeats) * len(frac) > 300:
            _err(method, "radii", "包含所有元素种类的半径映射；真实球面渲染≤300原子", repr(radii), "给定与 cell 同量纲的半径，或省略以点面积显示")
        for k in set(species):
            _scalar(method, f"radii[{k}]", radii[k], 0, strict=True)
    return cell, frac, species, repeats, bonds


def _morphology(method, b):
    v = _array(method, "vertices", b["vertices"], 2, 3)
    f = _indices(method, "faces", b["faces"], len(v), min_vertices=3)
    for face in f:
        offsets = v[face] - v[face].mean(axis=0)
        if np.linalg.matrix_rank(offsets, tol=max(1., np.linalg.norm(offsets))*1e-9) != 2:
            _err(method, "faces", "每个面片至少3个不共线共平面顶点", face, "核对网格面片；非平面多边形请先三角剖分")
    if b.get("face_labels") is not None:
        _names(method, "face_labels", b["face_labels"], len(f))
    if b.get("face_colors") is not None:
        _colors(method, b["face_colors"], len(f))
    if b.get("substrate_z") is not None:
        z = _scalar(method, "substrate_z", b["substrate_z"])
        if z > np.min(v[:, 2]) + 1e-8:
            _err(method, "substrate_z", "不高于最下方晶体顶点的基底高度", z, "先计算晶体与基底交线；本函数不切割晶体")
    return v, f


def _impedance(method, key, value):
    if np.ma.isMaskedArray(value) and np.ma.getmaskarray(value).any():
        _err(method, key, "无隐式屏蔽值的复数观测", "存在 masked 值", "先按频率显式处理缺测，保持观测与 frequency 一一对应")
    try:
        a = np.asarray(value)
    except (TypeError, ValueError):
        _err(method, key, "复数向量或规则 (N,2) 数组", repr(value), "不要传不规则嵌套列表")
    if a.ndim == 1 and np.iscomplexobj(a):
        re, im = a.real.astype(float), a.imag.astype(float)
    elif a.ndim == 2 and a.shape[1] == 2 and not np.iscomplexobj(a):
        a = _array(method, key, a, 2, 2)
        re, im = a[:, 0], a[:, 1]
    else:
        _err(method, key, "非空复数序列 (N,) 或实部、虚部数组 (N,2)", a.shape, "不要传已经翻转虚部的坐标；本图自动取 -Im(Z)")
    if not len(re) or not np.all(np.isfinite(re)) or not np.all(np.isfinite(im)):
        _err(method, key, "有限非空复阻抗", "无值或 NaN/Inf", "核查测量或拟合输出")
    return re, im


def _nyquist(method, b):
    re, im = _impedance(method, "impedance", b["impedance"])
    f = b.get("frequency")
    if f is not None:
        f = _array(method, "frequency", f, 1)
        if f.shape != re.shape or np.any(f <= 0):
            _err(method, "frequency", f"{len(re)} 个正频率值（Hz）", f.shape, "使频率与原观测顺序一致")
    if b.get("fit") is not None:
        _impedance(method, "fit", b["fit"])
    if b.get("label_indices") is not None:
        v = np.asarray(b["label_indices"])
        if f is None or v.ndim != 1 or v.dtype.kind not in "iu" or np.any((v < 0) | (v >= len(re))):
            _err(method, "label_indices", "提供 frequency 后的有效0基观测索引序列", repr(v), "仅标记需要说明的频率点")
    return re, im, f


def _chromaticity(method, b):
    x, y = _xy(method, b["x"], b["y"], chromatic=True)
    loc = _locus(method, b.get("spectral_locus"))
    if b.get("groups") is not None:
        _names(method, "groups", b["groups"], len(x))
    if b.get("gamut") is not None:
        ga = _array(method, "gamut", b["gamut"], 2, 2)
        if len(ga) < 3 or np.linalg.matrix_rank(ga - ga.mean(axis=0)) < 2:
            _err(method, "gamut", "三个或更多不共线顶点", ga.shape, "给出已知色域的 xy 顶点")
        _xy(method, ga[:, 0], ga[:, 1], chromatic=True)
    if b.get("white_point") is not None:
        w = _array(method, "white_point", b["white_point"], 1)
        if w.shape != (2,) or np.any(w < 0) or w.sum() > 1:
            _err(method, "white_point", "白点 xy 两个有限值", w, "提供明确观察者与白点条件计算出的 xy")
    if b.get("wavelength_labels") is not None:
        wl = _array(method, "wavelength_labels", b["wavelength_labels"], 1)
        if any(np.min(np.abs(loc[:, 0] - t)) > 1e-8 for t in wl):
            _err(method, "wavelength_labels", "光谱轨迹中实际存在的波长（nm）", wl, "标签必须来自输入的轨迹采样，不插值猜测")
    return x, y, loc


VALIDATORS = {
    "plot_chromaticity": _chromaticity, "plot_harris": _harris,
    "plot_geochemical_spider": _spider, "plot_classification": _classification,
    "plot_stereonet": _stereo, "plot_ipf_key": _ipf,
    "plot_crystal_cell": _crystal, "plot_crystal_morphology": _morphology, "plot_nyquist": _nyquist,
}


def validate_advanced(name, bound):
    """非绘图专用预检，供 pf.diagnose/validate 及方法入口共享。"""
    if name not in VALIDATORS:
        return None
    _v = VALIDATORS[name](name, bound)
    for k in ("line_width", "point_area", "node_width", "node_height"):
        if k in bound and bound[k] is not None:
            _scalar(name, k, bound[k], 0, strict=True)
    if "alpha" in bound:
        _scalar(name, "alpha", bound["alpha"], 0, 1)
    return _v


def _plot_groups(ax, x, y, groups, palette, point_area):
    if groups is None:
        ax.scatter(x, y, s=point_area, c=palette[0], edgecolors="white", linewidths=.65, zorder=5)
    else:
        groups = np.asarray([str(g) for g in groups])
        for i, g in enumerate(dict.fromkeys(groups)):
            flag = groups == g
            ax.scatter(x[flag], y[flag], s=point_area, color=palette[i % len(palette)],
                       edgecolors="white", linewidths=.65, label=g, zorder=5)
        ax.legend(loc="best", frameon=False)


def _pixel_colors(xx, yy):
    """Display-only sRGB approximation, clipped and normalized in linear RGB."""
    xyz = np.stack([xx, yy, 1-xx-yy], axis=-1)
    matrix = np.array([[3.2404542, -1.5371385, -.4985314],
                       [-.9692660, 1.8760108, .0415560],
                       [.0556434, -.2040259, 1.0572252]])
    rgb = np.maximum(xyz @ matrix.T, 0)
    rgb /= np.maximum(rgb.max(axis=-1, keepdims=True), 1e-12)
    return np.clip(np.where(rgb <= .0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - .055), 0, 1)


def _equal_3d(ax, xyz):
    lo, hi = xyz.min(axis=0), xyz.max(axis=0)
    span = np.maximum(hi-lo, max(np.max(hi-lo), 1e-6)*.05)
    center = .5*(lo+hi)
    for setter, c, w in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), center, span):
        setter(c-.56*w, c+.56*w)
    ax.set_box_aspect(span)


def _phase_cell_edges(cell, repeats):
    verts = np.array(list(product(*((0., float(k)) for k in repeats)))) @ cell
    for i in range(len(verts)):
        for j in range(i+1, len(verts)):
            if (i ^ j) in (1, 2, 4):
                yield verts[[i,j]]


class MaterialsAdvanced(PlotBase):
    """材料学与考古方向的可复用专项绘图方法。"""

    @drawing
    def plot_chromaticity(self, x, y, *, groups=None, spectral_locus=None, gamut=None, white_point=None,
                          wavelength_labels=None, color_background=True, point_area=55, line_width=1.35,
                          width_height=(7.2, 6.4), save_path=True, dpi=600):
        """CIE 1931 xy 色度图（2°标准观察者）。默认轨迹为 CIE 开放表，点为用户已计算的 xy。

        :param x: 色度横坐标，(N,)，无量纲
        :param y: 色度纵坐标，(N,)，无量纲；不等于亮度 Y
        :param groups: 可选组标签，与 x、y 等长
        :param spectral_locus: 严格按波长升序的 (K,3) 或 (K,4) 表：[λ(nm), x, y, (z)]；None 使用 CIE 2019 官方标准
        :param gamut: 可选已知色域的 xy 多边形顶点 (M,2)
        :param white_point: 可选明确观察者与光源条件的白点 (2,)
        :param wavelength_labels: 要标注且在轨迹中实际存在的波长（nm）；None 自动标常见波长（仅默认轨迹）
        :param color_background: 显示近似 sRGB 色域内着色；仅视觉辅助，不用于真实色差计算
        :param point_area: 散点面积 pt²
        :param line_width: 线宽 pt
        """
        x, y, loc = validate_advanced("plot_chromaticity", locals())
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        ax._no_grid = True
        ax.set(xlabel=self.x_label or "CIE x", ylabel=self.y_label or "CIE y", aspect="equal",
               xlim=(-.04, .80), ylim=(-.025, .90))
        xy = loc[:, 1:]
        if color_background:
            grid = np.linspace(0, 1, 400)
            xx, yy = np.meshgrid(grid, grid)
            inside = MplPath(np.vstack([xy, xy[0]]), closed=True).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
            rgb = _pixel_colors(xx, yy)
            rgba = np.dstack([rgb, inside * .78])
            ax.imshow(rgba, origin="lower", extent=(0, 1, 0, 1), interpolation="bilinear", zorder=0, aspect="equal")
        ax.plot(xy[:, 0], xy[:, 1], color="#33465a", lw=line_width, zorder=3)
        ax.plot(xy[[0,-1], 0], xy[[0,-1], 1], color="#33465a", lw=line_width, zorder=3)
        if wavelength_labels is None and spectral_locus is None:
            wavelength_labels = [450, 470, 480, 490, 500, 510, 520, 530, 540, 550, 570, 590, 610, 650]
        for w in (() if wavelength_labels is None else wavelength_labels):
            row = loc[np.argmin(np.abs(loc[:,0]-w))]
            dx, dy = row[1:] - np.array([.31,.33])
            norm = max(np.hypot(dx,dy), 1e-8)
            ax.annotate(str(int(w)) if float(w).is_integer() else str(w), row[1:], xytext=(10*dx/norm, 10*dy/norm),
                        textcoords="offset points", ha="center", va="center", fontsize=8, color="#33465a")
        if gamut is not None:
            ga = np.asarray(gamut, float)
            ax.plot(*np.vstack([ga,ga[0]]).T, linestyle="--", color="#394756", lw=line_width, label="色域", zorder=4)
        if white_point is not None:
            ax.scatter(*white_point, marker="+", color="#20252c", s=100, linewidth=1.5, zorder=6, label="白点")
        _plot_groups(ax,x,y,groups,self.color_palette,point_area)
        if groups is None and (gamut is not None or white_point is not None):
            ax.legend(frameon=False)
        self._save(save_path, "plot_chromaticity.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_harris(self, younger, older, *, nodes=None, node_groups=None, transitive_reduction=True,
                    arrows=False, node_width=.8, node_height=.48, line_width=1.1,
                    width_height=(9, 6.0), save_path=True, dpi=600):
        """Harris 地层关系图：年轻地层在上，早期地层在下，有向无环关系。

        :param younger: 年轻地层单元名称序列（每条边的上端），允许无边时为空
        :param older: 较早地层单元名称序列，与 younger 等长
        :param nodes: 全部唯一节点名称（可含孤立节点）；None 由边推导
        :param node_groups: 可选 {节点名称: 色组名} 映射；不声明组间年代关系
        :param transitive_reduction: 删除由其他路径已推导的边；False 保留直接输入关系
        :param arrows: 是否画向较早地层的箭头
        :param node_width: 节点框的数据坐标宽度
        :param node_height: 节点框的数据坐标高度
        :param line_width: 边线宽 pt
        """
        nodes, edges, rank = validate_advanced("plot_harris", locals())
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        levels = defaultdict(list)
        for n in nodes:
            levels[rank[n]].append(n)
        # Barycentric sweeps on adjacent ranks reduce crossings without changing the relation.
        adj = defaultdict(list)
        for a,b in edges:
            adj[a].append(b)
            adj[b].append(a)
        def positions():
            return {n: (i-(len(ls)-1)/2)*(node_width+.45) for _,ls in levels.items() for i,n in enumerate(ls)}
        for sweep in range(4):
            xs = positions()
            for r in sorted(levels, reverse=bool(sweep%2)):
                levels[r].sort(key=lambda n: np.mean([xs[q] for q in adj[n]]) if adj[n] else xs[n])
        xs = positions()
        ys = {n: rank[n] * (node_height+.75) for n in nodes}
        groups = node_groups or {}
        cols = {k:self.color_palette[i % len(self.color_palette)] for i,k in enumerate(dict.fromkeys(groups.values()))}
        from matplotlib.patches import FancyBboxPatch
        for a,b in edges:
            ax.add_patch(FancyArrowPatch((xs[a],ys[a]-node_height/2),(xs[b],ys[b]+node_height/2),
                                         arrowstyle="-|>" if arrows else "-", mutation_scale=11,
                                         color="#82909b", lw=line_width, shrinkA=1, shrinkB=1, zorder=1))
        for n in nodes:
            c = cols.get(groups.get(n), "#627d8c")
            ax.add_patch(FancyBboxPatch((xs[n]-node_width/2,ys[n]-node_height/2), node_width,node_height,
                                        boxstyle="round,pad=0.03,rounding_size=0.08",
                                        facecolor=c, edgecolor=c, linewidth=.7, alpha=.9,zorder=3))
            ax.text(xs[n],ys[n],n,ha="center",va="center",fontsize=self.style.font.note,color="white",zorder=4)
        ax.set(xlim=(min(xs.values())-node_width,max(xs.values())+node_width),
               ylim=(-node_height,max(ys.values())+node_height))
        ax.set_axis_off()
        if cols:
            from matplotlib.patches import Patch
            ax.legend(handles=[Patch(facecolor=c,label=str(k)) for k,c in cols.items()],
                      frameon=False,loc="upper right")
        self._save(save_path, "plot_harris.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_geochemical_spider(self, elements, values, reference, *, labels=None, below_detection=None,
                               reference_label="参考组成", line_width=1.5, marker="o", marker_size=5,
                               width_height=(10, 5.6), save_path=True, dpi=600):
        """地球化学标准化蛛网图。按显式元素顺序绘制浓度/参考浓度，对数纵轴。

        :param elements: 唯一元素名称序列 (P,)
        :param values: 样本浓度 (P,) 或 (S,P)，每行一套元素，未屏蔽值必须为正
        :param reference: 同量纲正参考浓度 (P,) 或 {元素名: 浓度}，不会自动假定地球化学基准
        :param labels: 系列名称 (S,)；None 生成编号
        :param below_detection: values 同形的布尔掩码；True 表示不绘制该点并中断曲线
        :param reference_label: 参考浓度来源名称
        :param line_width: 线宽 pt
        :param marker: 标记样式
        :param marker_size: 标记大小 pt（直径）
        """
        elements, ratio = validate_advanced("plot_geochemical_spider", locals())
        labels = None if labels is None else tuple(labels)
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        ax.set(xlabel=self.x_label or "元素", ylabel=self.y_label or "样本 / " + reference_label, yscale="log")
        assert ratio.ndim == 2
        ax.axhline(1, color="#627784", linestyle="--", lw=1, label="参考比值 1")
        for i, row in enumerate(ratio):
            ax.plot(range(len(elements)), row, color=self.color_palette[i % len(self.color_palette)], lw=line_width,
                    marker=marker, markersize=marker_size, label=str(labels[i]) if labels is not None else f"样本 {i+1}")
        ax.set_xticks(range(len(elements)), elements)
        ax.legend(frameon=False)
        self._save(save_path, "plot_geochemical_spider.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_classification(self, x, y, regions, scheme, *, groups=None, point_area=45, line_width=1.15,
                            label_regions=True, width_height=(8, 6), save_path=True, dpi=600):
        """通用成分分区图（包括 TAS 模板）。边界必须由用户按所用分类方案明确输入。

        :param x: (N,) 数值坐标，例如 SiO₂ 的无水基准质量百分数
        :param y: (N,) 数值坐标，例如 Na₂O+K₂O 的同基准质量百分数
        :param regions: {分区名: (K,2) 多边形顶点}；不自动推断正式分类边界
        :param scheme: 分类方案及来源说明，例如标准编号；示意必须明确声明
        :param groups: 与 x、y 对应的组标签；不按分区自动分类样本
        :param label_regions: 显示分区名
        :param point_area: 散点面积 pt²
        :param line_width: 边界线宽 pt
        """
        x, y, regions = validate_advanced("plot_classification", locals())
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        ax._no_grid = True
        ax.set(xlabel=self.x_label or "x", ylabel=self.y_label or "y", title=scheme)
        for i,(name, v) in enumerate(regions.items()):
            color = self.color_palette[i % len(self.color_palette)]
            ax.fill(*v.T, color=color, alpha=.13, zorder=0)
            ax.plot(*np.vstack([v,v[0]]).T,color=color,lw=line_width,zorder=2)
            if label_regions:
                p = v.mean(axis=0)
                polygon = MplPath(np.vstack([v,v[0]]), closed=True)
                if not polygon.contains_point(p):
                    xx, yy = np.meshgrid(np.linspace(v[:,0].min(),v[:,0].max(),36),
                                         np.linspace(v[:,1].min(),v[:,1].max(),36))
                    candidates=np.c_[xx.ravel(),yy.ravel()]
                    inside=candidates[polygon.contains_points(candidates)]
                    if len(inside):
                        p=inside[np.argmin(np.sum((inside-p)**2,axis=1))]
                ax.text(*p,name,color="#324b55",fontsize=self.style.font.note,ha="center",va="center",
                        bbox=dict(facecolor="white",edgecolor="none",alpha=.8,pad=1),zorder=3)
        _plot_groups(ax,x,y,groups,self.color_palette,point_area)
        self._save(save_path, "plot_classification.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_stereonet(self, strike, dip, *, projection="equal_area", bandwidth=15, levels=8, show_poles=True,
                       cmap="viridis", colorbar_label="相对极点密度（最大值归一）", point_area=24,
                       width_height=(7.5, 6.4), save_path=True, dpi=600):
        """下半球地质极点相对密度图。按右手规则输入走向、倾角，轴向球面核密度。

        :param strike: 右手规则走向 (N,)，[0,360) 度，倾向为走向+90°
        :param dip: 对应倾角 (N,)，[0,90] 度
        :param projection: equal_area（等面积 Schmidt）或 equal_angle（等角 Wulff）
        :param bandwidth: 球面核角带宽（度，1–90）；密度采用轴向核而非平面距离核
        :param levels: 等值色带级数（整数）
        :param show_poles: 是否显示输入极点
        :param cmap: 色图名称
        :param colorbar_label: 色条标题；相对密度最大值归一为1，不是百分比或计数
        :param point_area: 极点标记面积 pt²
        """
        strike,dip = validate_advanced("plot_stereonet",locals())
        fig,ax = plt.subplots(figsize=width_height, layout="constrained")
        ax._no_grid=True
        trend=np.deg2rad((strike-90)%360); plunge=np.deg2rad(90-dip)
        r = (np.sqrt(2)*np.sin((np.pi/2-plunge)/2) if projection=="equal_area" else np.tan((np.pi/2-plunge)/2))
        px,py = r*np.sin(trend),r*np.cos(trend)
        normals=np.c_[np.cos(plunge)*np.sin(trend),np.cos(plunge)*np.cos(trend),np.sin(plunge)]
        grid=np.linspace(-1,1,201)
        X,Y=np.meshgrid(grid,grid); rad=np.hypot(X,Y); valid=rad<=1
        rr=rad[valid]; t=np.arctan2(X[valid],Y[valid])
        colat=2*np.arcsin(rr/np.sqrt(2)) if projection=="equal_area" else 2*np.arctan(rr)
        vec=np.c_[np.sin(colat)*np.sin(t),np.sin(colat)*np.cos(t),np.cos(colat)]
        kappa=1/np.deg2rad(bandwidth)**2
        values=np.zeros(len(vec))
        # Chunk over input poles to bound peak memory without changing density.
        for i in range(0,len(normals),256):
            values+=np.exp(kappa*(np.abs(np.clip(vec@normals[i:i+256].T,-1,1))-1)).sum(axis=1)
        Z=np.full(rad.shape,np.nan); Z[valid]=values/values.max()
        im=ax.contourf(X,Y,np.ma.masked_invalid(Z),levels=np.linspace(0,1,levels+1),cmap=cmap,zorder=1)
        ax.add_patch(Circle((0,0),1,fill=False,color="#354456",lw=1.1,zorder=2))
        for rr in [.35,.68]:
            ax.add_patch(Circle((0,0),rr,fill=False,color="white",alpha=.35,lw=.7,zorder=2))
        for a in np.deg2rad(np.arange(0,360,45)):
            ax.plot([0,np.sin(a)],[0,np.cos(a)],color="white",alpha=.35,lw=.65,zorder=2)
        if show_poles:
            ax.scatter(px,py,s=point_area,facecolor="white",edgecolor="#203447",linewidth=.7,zorder=3,alpha=.85)
        for x,y,t in [(0,1.08,"N"),(1.08,0,"E"),(0,-1.08,"S"),(-1.08,0,"W")]:
            ax.text(x,y,t,ha="center",va="center",color="#354456")
        ax.set(xlim=(-1.16,1.16),ylim=(-1.16,1.16),aspect="equal")
        ax.set_axis_off()
        fig.colorbar(im,ax=ax,shrink=.72,pad=.03,label=colorbar_label)
        self._save(save_path,"plot_stereonet.png",dpi)
        self._finish()
        return fig

    @drawing
    def plot_ipf_key(self, x, y, colors, symmetry, *, triangles=None, boundary=None, vertex_labels=None,
                     point_area=35, line_width=1.1, width_height=(6.3,6), save_path=True,dpi=600):
        """晶体反极图（IPF）外部色键显示。不计算取向分区或由RGB推断晶体对称性。

        :param x: 外部对称性处理后的二维投影横坐标 (N,)
        :param y: 对应纵坐标 (N,)
        :param colors: triangles 为 None 时每点一个颜色，否则每面一个已算颜色；RGB(A) 0–1 或色号
        :param symmetry: 外部采用的晶体点群、投影及颜色约定说明
        :param triangles: 外部给出的三角面索引 (M,3)，整数、0基；不自动生成三角网
        :param boundary: 基本区的边界顶点 (K,2)
        :param vertex_labels: {0基节点索引: 晶向标签}，仅标注已知位置
        :param point_area: 点面积 pt²（点式色键）
        :param line_width: 边界线宽 pt
        """
        x,y,tri,rgba,boundary=validate_advanced("plot_ipf_key",locals())
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        ax._no_grid=True
        ax.set(title=symmetry,aspect="equal")
        xy=np.c_[x,y]
        if tri is None:
            ax.scatter(x,y,c=rgba,s=point_area,linewidths=0)
        else:
            coll=PolyCollection([xy[t] for t in tri],facecolors=rgba,edgecolors="face",linewidths=.1)
            ax.add_collection(coll)
        if boundary is not None:
            ax.plot(*np.vstack([boundary,boundary[0]]).T,color="#344955",lw=line_width)
        for idx,t in (vertex_labels or {}).items():
            outward=xy[idx]-xy.mean(axis=0)
            norm=max(np.linalg.norm(outward),1e-12)
            ax.annotate(str(t),xy[idx],xytext=tuple(9*outward/norm),textcoords="offset points",
                        ha="center",va="center",color="#2a4350")
        ax.autoscale_view(); ax.margins(.09); ax.set_axis_off()
        self._save(save_path,"plot_ipf_key.png",dpi)
        self._finish()
        return fig

    @drawing
    def plot_crystal_cell(self, cell, fractional, species, *, repeats=(1,1,1), bonds=None, radii=None,
                          point_area=145, line_width=1.1, elevation=24, azimuth=-55,
                          width_height=(7.5,6.3), save_path=True,dpi=600):
        """晶胞与原子结构。用分数坐标和晶胞基矢计算笛卡尔位置，可显式周期复制。

        :param cell: (3,3) 晶胞矩阵，每行分别为 a、b、c 矢量，其单位由用户明确
        :param fractional: (N,3) 每行唯一原子的分数坐标，半开区间 [0,1)
        :param species: (N,) 元素或占位种类标签
        :param repeats: 三个正整数，沿晶格矢量复制；保留半开晶胞避免重复原子
        :param bonds: 可选 (K,2) 零基索引，在每个复制晶胞内绘制；不推断或自动补跨周期化学键
        :param radii: 可选 {species: 半径} 映射，与 cell 同单位；绘制真实尺度球面；不是内置原子半径标准
        :param point_area: 未给定 radii 时散点面积 pt²，不代表物理原子半径
        :param line_width: 晶胞边和键线宽 pt
        :param elevation: 仰角（度）
        :param azimuth: 方位角（度）
        """
        cell,frac,species,repeats,bonds=validate_advanced("plot_crystal_cell",locals())
        fig=plt.figure(figsize=width_height,layout="constrained")
        ax=fig.add_subplot(projection="3d")
        offsets=np.array(list(product(*(range(k) for k in repeats))))
        xyz=((frac[None,:,:]+offsets[:,None,:])@cell).reshape(-1,3)
        groups=np.tile(species,len(offsets))
        colors={s:self.color_palette[i%len(self.color_palette)] for i,s in enumerate(dict.fromkeys(species))}
        for e in _phase_cell_edges(cell,repeats):
            ax.plot(*e.T,color="#61798b",lw=line_width,alpha=.85)
        if bonds is not None:
            for offset in offsets:
                pos=(frac+offset)@cell
                for b in bonds:
                    ax.plot(*pos[b].T,color="#99a8b2",lw=line_width,alpha=.8)
        if radii is None:
            for group,c in colors.items():
                ax.scatter(*xyz[groups==group].T,s=point_area,c=c,edgecolors="white",linewidths=.55,
                           depthshade=True,label=group)
        else:
            t,p=np.meshgrid(np.linspace(0,2*np.pi,24),np.linspace(0,np.pi,12))
            unit=np.stack([np.cos(t)*np.sin(p),np.sin(t)*np.sin(p),np.cos(p)],axis=-1)
            for group,c in colors.items():
                for pos in xyz[groups==group]:
                    sphere=unit*radii[group]+pos
                    ax.plot_surface(*sphere.transpose(2,0,1),color=c,linewidth=0,shade=True)
                ax.scatter([],[],[],c=c,s=point_area,label=group)
        corners=np.array(list(product(*((0.,float(k)) for k in repeats))))@cell
        extent=np.vstack([corners,xyz])
        if radii is not None:
            radius=np.array([radii[s] for s in groups])[:,None]
            extent=np.vstack([extent,xyz-radius,xyz+radius])
        _equal_3d(ax,extent)
        ax.view_init(elev=elevation,azim=azimuth); ax.set_axis_off()
        ax.legend(frameon=False,loc="upper right")
        self._save(save_path,"plot_crystal_cell.png",dpi)
        self._finish()
        return fig

    @drawing
    def plot_crystal_morphology(self, vertices, faces, *, substrate_z=None, face_labels=None, face_colors=None,
                                alpha=.85, line_width=1.1, elevation=25, azimuth=-55,
                                width_height=(7.6,6.2), save_path=True,dpi=600):
        """外部计算晶体形貌与基底网格的三维示意。不求解 Wulff / Winterbottom 平衡形貌。

        :param vertices: (N,3) 同量纲笛卡尔顶点
        :param faces: 多边形顶点索引序列（0基，每面至少3个共面顶点）
        :param substrate_z: 已定义的水平基底高度；不得穿过晶体内部
        :param face_labels: (M,) 外部晶面名称或索引；不推断 Miller 指数
        :param face_colors: (M,) 各面有效颜色
        :param alpha: 面片透明度
        :param line_width: 棱线宽 pt
        :param elevation: 仰角（度）
        :param azimuth: 方位角（度）
        """
        v,f=validate_advanced("plot_crystal_morphology",locals())
        fig=plt.figure(figsize=width_height,layout="constrained")
        ax=fig.add_subplot(projection="3d")
        polys=[v[face] for face in f]
        if face_colors is None:
            fc=[self.color_palette[i%len(self.color_palette)] for i in range(len(f))]
        else:
            fc=face_colors
        coll=Poly3DCollection(polys,facecolors=fc,edgecolors="#f8faf8",linewidths=line_width,alpha=alpha,shade=True)
        ax.add_collection3d(coll)
        if face_labels is not None:
            for poly,label in zip(polys,face_labels):
                p=poly.mean(axis=0)
                ax.text(*p,str(label),fontsize=self.style.font.note,color="#203447",ha="center",va="center")
        extent=v
        if substrate_z is not None:
            low,high=v.min(axis=0),v.max(axis=0)
            margin=.16*max(high[0]-low[0],high[1]-low[1],1e-9)
            plane=np.array([[low[0]-margin,low[1]-margin,substrate_z],[high[0]+margin,low[1]-margin,substrate_z],
                            [high[0]+margin,high[1]+margin,substrate_z],[low[0]-margin,high[1]+margin,substrate_z]])
            pc=Poly3DCollection([plane],facecolors="#9caeb2",edgecolors="#72858b",alpha=.35,linewidths=.8)
            ax.add_collection3d(pc)
            extent=np.vstack([v,plane])
        _equal_3d(ax,extent); ax.view_init(elev=elevation,azim=azimuth);ax.set_axis_off()
        self._save(save_path,"plot_crystal_morphology.png",dpi)
        self._finish()
        return fig

    @drawing
    def plot_nyquist(self, impedance, *, frequency=None, fit=None, label_indices=None, unit="Ω", point_area=38,
                      line_width=1.6, connect=False, equal_aspect=True, width_height=(7.6,5.7),
                      save_path=True,dpi=600):
        """电化学阻抗 Nyquist 图，横轴 Re(Z)，纵轴 -Im(Z)。不替用户拟合等效电路。

        :param impedance: 复阻抗数组 (N,) 或原始 [Re(Z), Im(Z)] 数值矩阵 (N,2)，统一阻抗单位
        :param frequency: 可选 (N,) 正频率（Hz），与阻抗原始顺序一致
        :param fit: 可选独立网格上的拟合/理论复阻抗 (M,) 或 (M,2)，不会自动拟合
        :param label_indices: 频率标记用观测索引序列（0基）；必须传 frequency
        :param unit: Re/Im 轴使用的阻抗单位，默认 Ω；不进行单位转换
        :param point_area: 测点面积 pt²
        :param line_width: 连接线/拟合线宽 pt
        :param connect: 是否按输入顺序连接实测点，默认不排序不连线
        :param equal_aspect: 是否保持实部与负虚部轴的比例一致
        """
        re,im,f=validate_advanced("plot_nyquist",locals())
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        ax.set(xlabel=self.x_label or f"Re(Z) / {unit}",ylabel=self.y_label or f"−Im(Z) / {unit}")
        if equal_aspect:
            ax.set_aspect("equal",adjustable="box")
        if fit is not None:
            fr,fi=_impedance("plot_nyquist","fit",fit)
            ax.plot(fr,-fi,color=self.color_palette[1%len(self.color_palette)],lw=line_width,label="输入拟合")
        if connect:
            ax.plot(re,-im,color=self.color_palette[0],lw=line_width,alpha=.65)
        ax.scatter(re,-im,c=self.color_palette[0],edgecolors="white",linewidth=.55,s=point_area,zorder=4,
                   label="输入测点")
        if label_indices is not None:
            for i in label_indices:
                side = -1 if re[i] > np.median(re) else 1
                dy = -9 if -im[i] > -np.median(im) else 9
                ax.annotate(f"{f[i]:.3g} Hz",(re[i],-im[i]),xytext=(7*side,dy),textcoords="offset points",
                            ha="left" if side>0 else "right",va="top" if dy<0 else "bottom",
                            fontsize=self.style.font.note,color="#526b7b")
            ax.margins(x=.12,y=.15)
        ax.axhline(0,color="#788a96",lw=.7,ls="--")
        ax.legend(frameon=False)
        self._save(save_path,"plot_nyquist.png",dpi)
        self._finish()
        return fig
