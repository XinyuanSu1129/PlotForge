"""Per-edge display overrides for an undirected network. Never changes weights."""

from collections.abc import Mapping, Sequence
from numbers import Integral, Real
import numpy as np
from matplotlib.colors import is_color_like
from matplotlib.lines import Line2D
from .errors import ParameterError, ParameterTypeError


def edge_overrides(values, labels, specs):
    if specs is None:
        return {}
    def fail(field, expected, actual, suggestion, cls=ParameterError):
        raise cls("plot_network", field, expected, repr(actual)[:160], suggestion)
    a = np.asarray(values)
    names = list(labels if labels is not None else getattr(values, "columns", range(1,len(a)+1)))
    if not isinstance(specs, Sequence) or isinstance(specs, (str,bytes)):
        fail("edge_styles", "字典列表", specs, "例如 [{'source':0,'target':1,'line_style':'--'}]", ParameterTypeError)
    result = {}
    for k, spec in enumerate(specs):
        path = f"edge_styles[{k}]"
        allowed = {"source", "target", "line_style", "line_color", "line_width", "alpha"}
        if not isinstance(spec, Mapping):
            fail(path, "字典", spec, "每项指定源、目标、样式", ParameterTypeError)
        if not {"source","target"} <= spec.keys() or spec.keys() - allowed:
            fail(path, f"source/target 必填；可选 {sorted(allowed-{'source','target'})}", list(spec),
                 "查 pf.schema('network')", ParameterTypeError)
        pair = []
        for field in ("source","target"):
            v = spec[field]
            if isinstance(v, Integral) and not isinstance(v,bool) and 0 <= v < len(a):
                pair.append(int(v))
            elif isinstance(v,str) and names.count(v) == 1:
                pair.append(names.index(v))
            else:
                fail(path+"."+field, "从0开始的有效节点序号或唯一字符串标签", v, "核对 labels 和矩阵行列顺序")
        i,j = sorted(pair)
        if i==j or a[i,j]==0:
            fail(path, "非对角且非零权重的已有边", pair, "样式不能创建新的关系；先核对权重矩阵")
        if (i,j) in result:
            fail(path, "同一无向边只指定一次", pair, "合并反向或重复记录")
        out = {}
        for key, native in (("line_color","color"),("line_width","linewidth"),("line_style","linestyle"),("alpha","alpha")):
            if key not in spec:
                continue
            v = spec[key]
            if key == "line_color" and not is_color_like(v):
                fail(path+"."+key, "有效颜色", v, "例如 '#659C9C'")
            elif key == "line_style":
                try:
                    Line2D([], [], linestyle=v)
                except (TypeError, ValueError):
                    fail(path+"."+key, "有效线型", v, "例如 '-', '--', '-.', ':'")
            elif key in ("line_width","alpha") and (not isinstance(v,Real) or isinstance(v,bool) or
                    not np.isfinite(v) or v < 0 or key=="alpha" and v>1):
                fail(path+"."+key, "非负有限点数" if key=="line_width" else "0 至 1", v, "检查显示参数")
            out[native] = v
        result[i,j] = out
    return result
