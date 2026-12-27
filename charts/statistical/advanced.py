"""专用统计图。仅使用 NumPy、SciPy、scikit-learn 与 Matplotlib。
输入数据不可静默删行、截断、填补或重算外部统计量。
"""
from inspect import signature
from numbers import Integral, Real

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from matplotlib.patches import Rectangle, Patch
from scipy.stats import norm
from sklearn.metrics import det_curve

from ...core.base import PlotBase, drawing
from ...data.errors import ParameterError


def _error(name, parameter, expected, actual, suggestion):
    raise ParameterError(name, parameter, expected, actual, suggestion)


def _array(name, parameter, value, dims=(1,), minimum=1):
    if np.ma.isMaskedArray(value) and np.ma.getmaskarray(value).any():
        _error(name, parameter, "完整有限观测", "存在 masked 值", "按统计方法显式处理缺测；ACF 必须保持原始等间隔时间顺序")
    try:
        arr = np.asarray(value, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ParameterError(name, parameter, "有限数值序列或矩阵", type(value).__name__,
                             "核对数值列；先显式处理缺失值") from exc
    if arr.ndim not in dims or arr.size < minimum or not np.isfinite(arr).all():
        _error(name, parameter, f"非空且有限的 {dims} 维数组（至少 {minimum} 个值）",
               f"shape={arr.shape}", "核对形状和缺失值；不要补齐或截断数据")
    return arr


def _pair(name, **values):
    arrays = {k: _array(name, k, v) for k, v in values.items()}
    if len({len(v) for v in arrays.values()}) != 1:
        _error(name, ", ".join(arrays), "等长配对", str({k: len(v) for k, v in arrays.items()}),
               "核对同一观测对应的行；不截断数据")
    return arrays


def _labels(name, parameter, labels, size, *, default=None, unique=False):
    if labels is None:
        labels = default if default is not None else [str(i+1) for i in range(size)]
    if isinstance(labels, (str, bytes)):
        _error(name, parameter, f"{size} 个标签形成的序列", repr(labels), "用列表或一维序列")
    try:
        out = [str(x) for x in labels]
    except TypeError as exc:
        raise ParameterError(name, parameter, "标签序列", repr(labels), "用列表或一维序列") from exc
    if len(out) != size or (unique and len(set(out)) != size):
        _error(name, parameter, f"{size} 个{'互异' if unique else ''}标签", f"{len(out)} 个",
               "标签应与数据按位置一一对应")
    return out


def _bounded(name, parameter, value, low, high, *, open_interval=False):
    if (not isinstance(value, Real) or isinstance(value, (bool, np.bool_)) or not np.isfinite(value)
            or not (low < value < high if open_interval else low <= value <= high)):
        _error(name, parameter, f"{'(' if open_interval else '['}{low}, {high}{')' if open_interval else ']'} 内有限数值",
               repr(value), "按参数定义设置范围")
    return float(value)


def _integer(name, parameter, value, lo, hi):
    if not isinstance(value, Integral) or isinstance(value, (bool, np.bool_)) or not lo <= value <= hi:
        _error(name, parameter, f"{lo} 至 {hi} 的整数", repr(value), "按数据长度设定")
    return int(value)


def _binary(name, truth, scores, positive, probability=False):
    import pandas as pd
    y = np.asarray(truth, dtype=object)
    s = _array(name, "y_score", scores)
    if y.ndim != 1 or y.shape != s.shape or pd.isna(y).any():
        _error(name, "y_true, y_score", "等长、无缺失的一维配对列",
               f"y_true.shape={y.shape}, y_score.shape={s.shape}", "对同一批样本提供标签与分数")
    if any(isinstance(v, Real) and not np.isfinite(v) for v in y):
        _error(name, "y_true", "有限的分类标签", "存在无穷标签", "核对真实分类标签")
    try:
        classes = set(y)
        valid = len(classes) == 2 and positive in classes
    except TypeError:
        valid = False
    if not valid:
        _error(name, "y_true, positive", "恰好两类且 positive 为其中一类",
               "类别数或正类不符合要求", "指定真实正类标签；多分类需分别构造 one-vs-rest")
    if probability and ((s < 0) | (s > 1)).any():
        _error(name, "y_score", "0 到 1 的预测概率", f"min={s.min():g}, max={s.max():g}",
               "概率校准使用概率，不直接使用 logits 或任意评分")
    return (y == positive).astype(int), s


def _validated(name, b):
    """方法专属预检。返回经检查的输入，绘图与 diagnose 共用。"""
    for key in ("point_area", "max_point_area", "marker_size", "line_width"):
        if key in b:
            v = b[key]
            if not isinstance(v, Real) or isinstance(v, (bool, np.bool_)) or not np.isfinite(v) or v < 0:
                _error(name, key, "有限非负尺寸", repr(v), "尺寸不得为负或缺失")
    if name == "plot_influence" and b["max_point_area"] < b["point_area"]:
        _error(name, "max_point_area", "不小于 point_area", repr(b["max_point_area"]), "调整气泡面积上限")
    if name == "plot_taylor":
        y = _array(name, "observed", b["observed"], minimum=2)
        p = np.atleast_2d(_array(name, "predicted", b["predicted"], dims=(1, 2), minimum=2))
        if p.shape[1] != len(y):
            _error(name, "predicted, observed", "predicted=(模型数, 样本数)，observed=(样本数,)",
                   f"{p.shape}, {y.shape}", "每行一个模型、同一批配对样本；必要时转置")
        if np.std(y) <= 0 or (np.std(p, axis=1) <= 0).any():
            _error(name, "observed, predicted", "所有序列方差大于零", "存在常量序列", "常量序列相关系数未定义")
        labels = _labels(name, "labels", b["labels"], p.shape[0], default=[f"Model {i+1}" for i in range(len(p))], unique=True)
        return y, p, labels
    if name in ("plot_calibration", "plot_det"):
        y, s = _binary(name, b["y_true"], b["y_score"], b["positive"], probability=name == "plot_calibration")
        if name == "plot_calibration":
            _integer(name, "bins", b["bins"], 2, 1000)
            if b["strategy"] not in ("uniform", "quantile"):
                _error(name, "strategy", "uniform 或 quantile", repr(b["strategy"]), "uniform 为等宽；quantile 为分位数")
        return y, s
    if name == "plot_acf":
        x = _array(name, "values", b["values"], minimum=2)
        if not np.std(x) > 0:
            _error(name, "values", "至少两个且非常量的有限观测", "常量序列", "零方差序列自相关未定义")
        lag = min(40, len(x)-1) if b["max_lags"] is None else _integer(name, "max_lags", b["max_lags"], 1, len(x)-1)
        if b["confidence_level"] is not None:
            _bounded(name, "confidence_level", b["confidence_level"], 0, 1, open_interval=True)
        return x, lag
    if name == "plot_kaplan_meier":
        d = _array(name, "durations", b["durations"])
        e = _array(name, "events", b["events"])
        if d.shape != e.shape or (d < 0).any() or not np.isin(e, [0, 1]).all():
            _error(name, "durations, events", "等长非负持续时间与 0/1 事件标志", f"{d.shape}, {e.shape}",
                   "1 表示事件；0 表示右删失；持续时间非负")
        if b["confidence_level"] is not None:
            _bounded(name, "confidence_level", b["confidence_level"], 0, 1, open_interval=True)
        return d, e.astype(int)
    if name == "plot_influence":
        d = _pair(name, leverage=b["leverage"], residuals=b["residuals"], cooks_distance=b["cooks_distance"])
        h, r, c = d.values()
        if ((h < 0) | (h > 1)).any() or (c < 0).any():
            _error(name, "leverage, cooks_distance", "杠杆值在 [0,1]，Cook 距离非负", "范围不符",
                   "从已拟合回归诊断中提供杠杆值和 Cook 距离")
        labels = _labels(name, "labels", b["labels"], len(h))
        _integer(name, "annotate_top", b["annotate_top"], 0, max(len(h), 3))
        if b["leverage_threshold"] is not None:
            _bounded(name, "leverage_threshold", b["leverage_threshold"], 0, 1)
        return h, r, c, labels
    if name == "plot_contour_funnel":
        d = _pair(name, effect=b["effect"], standard_errors=b["standard_errors"])
        x, se = d.values()
        if (se <= 0).any():
            _error(name, "standard_errors", "严格大于零", f"min={se.min():g}", "提供效应量的标准误，不是方差")
        null = b["null_effect"]
        if not isinstance(null, Real) or not np.isfinite(null):
            _error(name, "null_effect", "有限数值", repr(null), "效应尺度上输入检验原假设")
        if b["reference"] is not None and (not isinstance(b["reference"], Real) or not np.isfinite(b["reference"])):
            _error(name, "reference", "有限数值或 None", repr(b["reference"]), "若已有总体效应估计则传入")
        return x, se
    if name == "plot_functional_boxplot":
        x = _array(name, "x", b["x"], minimum=2)
        y = _array(name, "samples", b["samples"], dims=(2,))
        if y.shape[1] != len(x) or y.shape[0] < 2 or not np.all(np.diff(x) > 0):
            _error(name, "x, samples", "严格递增 x，samples=(曲线数≥2, len(x))",
                   f"{x.shape}, {y.shape}", "每行是一整条同域、同网格曲线；不排序或插补")
        _bounded(name, "central_fraction", b["central_fraction"], 0, 1, open_interval=True)
        f = b["fence_factor"]
        if not isinstance(f, Real) or not np.isfinite(f) or f < 0:
            _error(name, "fence_factor", "有限非负数", repr(f), "默认 1.5 倍中央包络范围")
        return x, y
    if name == "plot_mosaic":
        import pandas as pd
        src = b["values"]
        a = _array(name, "values", src, dims=(2,))
        if not a.size or (a < 0).any() or not np.isfinite(a.sum()) or not a.sum() > 0:
            _error(name, "values", "非负且总量大于零的二维频数矩阵", f"sum={a.sum():g}",
                   "输入交叉频数，行是第一类别，列是第二类别")
        rows = _labels(name, "row_labels", b["row_labels"], a.shape[0],
                       default=list(map(str, src.index)) if isinstance(src, pd.DataFrame) else None, unique=True)
        cols = _labels(name, "column_labels", b["column_labels"], a.shape[1],
                       default=list(map(str, src.columns)) if isinstance(src, pd.DataFrame) else None, unique=True)
        return a, rows, cols
    if name == "plot_shap_waterfall":
        c = _array(name, "contributions", b["contributions"])
        labels = _labels(name, "labels", b["labels"], len(c), unique=True)
        base = b["base_value"]
        if not isinstance(base, Real) or not np.isfinite(base):
            _error(name, "base_value", "有限数值", repr(base), "提供同一输出尺度上的 SHAP 基线")
        if b["max_display"] is not None:
            if not isinstance(b["max_display"], Integral) or isinstance(b["max_display"], (bool, np.bool_)) or b["max_display"] < 1:
                _error(name, "max_display", "正整数", repr(b["max_display"]), "可大于特征数量（此时显示所有特征）")
        return float(base), c, labels
    return None


def validate_advanced(name, bound):
    """供公共 prepare 调用；只校验，不绘制或拟合。"""
    method = StatisticalAdvanced.__dict__.get(name)
    if method is None or not name.startswith("plot_"):
        return
    data = {p: v.default for p, v in signature(method).parameters.items()}
    data.update(bound)
    _validated(name, data)


def _finish(p, name, save_path, dpi, stats):
    p._save(save_path, name + ".png", dpi)
    p._finish()
    return stats


class StatisticalAdvanced(PlotBase):
    """统计与模型专用单图；statistics 返回可复核的统计值。"""

    @drawing
    def plot_taylor(self, observed, predicted, *, labels=None, normalize=False,
                    point_area=75, width_height=(7.2, 6), save_path=True, dpi=600):
        """泰勒图。角度为 arccos(r)，径向为总体标准差，虚线为中心化 RMSE。
        :param observed: (N,) 同批参考观测
        :param predicted: (N,) 或 (M,N)，每行一个模型
        :param labels: M 个模型名称
        :param normalize: 用观测标准差归一标准差和中心化 RMSE
        :param point_area: 标记面积 pt²
        """
        y, p, labels = _validated("plot_taylor", locals())
        sd_ref = float(np.std(y))
        sd = np.std(p, axis=1)
        correlations = np.clip(np.array([np.corrcoef(y, q)[0, 1] for q in p]), -1, 1)
        crmse = np.sqrt(np.mean(((p - p.mean(axis=1)[:, None]) - (y - y.mean()))**2, axis=1))
        scale = sd_ref if normalize else 1.
        ref, radii = sd_ref/scale, sd/scale
        fig, ax = plt.subplots(figsize=width_height, subplot_kw={"projection": "polar"}, layout="constrained")
        extent = 180 if (correlations < 0).any() else 90
        top = max(ref, radii.max()) * 1.25
        theta = np.linspace(0, np.deg2rad(extent), 200)
        rad = np.linspace(0, top, 180)
        T, R = np.meshgrid(theta, rad)
        E = np.sqrt(np.maximum(0, R**2 + ref**2 - 2*R*ref*np.cos(T)))
        contours = ax.contour(T, R, E, levels=5, colors="#89959b", linewidths=.8, linestyles="dashed")
        # Place RMSE labels only well inside the polar sector. Avoid the radial tick labels and outer arc.
        for level, segments in zip(contours.levels, contours.allsegs):
            for seg in segments:
                if len(seg)<3:
                    continue
                angle, radius = seg.T
                candidates = np.flatnonzero((angle > np.deg2rad(15)) &
                    (angle < np.deg2rad(extent-15)) & (radius > top*.20) & (radius < top*.84))
                if len(candidates):
                    at = seg[candidates[len(candidates)//2]]
                    ax.clabel(contours, levels=[level], manual=[tuple(at)],
                              fontsize=self.style.font.note, fmt="%.2g")
                    break
        ax.plot(theta, [ref]*len(theta), color="#6b7d83", lw=1, ls=":")
        ax.scatter([0], [ref], color="#273d48", marker="*", s=point_area*1.6, label="Reference", zorder=5, clip_on=False)
        for i, (angle, radius, label) in enumerate(zip(np.arccos(correlations), radii, labels)):
            ax.scatter(angle, radius, color=self.color_palette[i % len(self.color_palette)],
                       s=point_area, label=label, edgecolors="white", lw=.6, zorder=5)
        corr_ticks = ([1, .99, .95, .9, .8, .6, .4, .2, 0] if extent == 90 else
                      [1, .9, .7, .5, 0, -.5, -.7, -.9, -1])
        ax.set_thetamin(0); ax.set_thetamax(extent)
        ax.set_xticks(np.arccos(corr_ticks), [f"{c:g}" for c in corr_ticks])
        ax.set_ylim(0, top)
        ax.tick_params(axis="y", pad=5, labelsize=self.style.font.note)
        ax.set_ylabel("Normalized standard deviation" if normalize else "Standard deviation", labelpad=28)
        ax.set_title("Taylor diagram · correlation along arc", pad=30)
        ax.legend(loc="upper right", bbox_to_anchor=(1.29, 1.05))
        stats = {"reference_std":sd_ref,"std":sd.tolist(),"correlation":correlations.tolist(),
                 "centered_rmse":crmse.tolist(),"normalized":bool(normalize),"models":labels,
                 "plotted_reference_std":float(ref),"plotted_std":radii.tolist(),
                 "plotted_centered_rmse":(crmse/scale).tolist()}
        return _finish(self, "plot_taylor", save_path, dpi, stats)

    @drawing
    def plot_calibration(self, y_true, y_score, *, positive=1, bins=10, strategy="uniform",
                         line_width=2, marker_size=6, width_height=(6.8, 5.6), save_path=True, dpi=600):
        """二分类概率校准图（reliability diagram）。空箱不绘制，统计保留计数。
        :param y_true: 真实二分类标签
        :param y_score: 正类预测概率 (N,)，范围 [0,1]
        :param positive: 正类标签
        :param bins: 目标箱数（分位数边界重合时合并）
        :param strategy: uniform 等宽 / quantile 分位数
        """
        y, p = _validated("plot_calibration", locals())
        edges = np.linspace(0,1,bins+1) if strategy=="uniform" else np.unique(np.r_[0,np.quantile(p,np.arange(1,bins)/bins),1])
        ix = np.minimum(np.searchsorted(edges,p,side="right")-1,len(edges)-2)
        count = np.bincount(ix,minlength=len(edges)-1)
        mean = np.divide(np.bincount(ix,weights=p,minlength=len(count)),count,
                         out=np.full(count.shape,np.nan),where=count>0)
        rate = np.divide(np.bincount(ix,weights=y,minlength=len(count)),count,
                         out=np.full(count.shape,np.nan),where=count>0)
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        ax.plot([0,1],[0,1], color="#7b8b92", lw=1.25, ls="--", label="Perfect calibration")
        ax.plot(mean,rate,marker="o",ms=marker_size,lw=line_width,
                color=self.color_palette[0], label=f"Brier = {np.mean((p-y)**2):.3f}")
        ax.set(xlabel=self.x_label or "Mean predicted probability",ylabel=self.y_label or "Observed positive fraction",
               xlim=(-.025,1.025),ylim=(-.025,1.025),aspect="equal")
        ax.legend(loc="lower right")
        stats={"edges":edges.tolist(),"counts":count.tolist(),
               "mean_probability":[float(v) if np.isfinite(v) else None for v in mean],
               "positive_fraction":[float(v) if np.isfinite(v) else None for v in rate],
               "brier_score":float(np.mean((p-y)**2)),"strategy":strategy}
        return _finish(self,"plot_calibration",save_path,dpi,stats)

    @drawing
    def plot_acf(self, values, *, max_lags=None, confidence_level=.95, line_width=1.5,
                 marker_size=5, width_height=(8,4.5), save_path=True,dpi=600):
        """等间隔序列的样本自相关。白噪声近似区间仅作诊断。
        :param values: 保留真实时间顺序的等间隔一维序列
        :param max_lags: 最大滞后期，小于序列长度
        :param confidence_level: 0-1；None 不显示 ±z/sqrt(N) 白噪声参考线
        """
        x, m = _validated("plot_acf", locals())
        z=x-x.mean(); den=z@z
        vals=np.array([z[:len(z)-k]@z[k:]/den for k in range(m+1)])
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        levels=np.arange(m+1); color=self.color_palette[0]
        ci=None if confidence_level is None else float(norm.ppf((1+confidence_level)/2)/np.sqrt(len(z)))
        if ci is not None:
            ax.axhspan(-ci,ci,color=color,alpha=.12,label=f"{confidence_level:.0%} white-noise band")
        ax.axhline(0,color="#849398",lw=1)
        ax.vlines(levels,0,vals,color=color,lw=line_width)
        ax.scatter(levels,vals,color=color,s=marker_size**2,zorder=3)
        ax.set(xlabel=self.x_label or "Lag (sampling intervals)",ylabel=self.y_label or "Autocorrelation",
               xlim=(-.55,m+.55),ylim=(-1.07,1.07))
        if ci is not None: ax.legend(loc="upper right")
        return _finish(self,"plot_acf",save_path,dpi,{"lags":levels.tolist(),"acf":vals.tolist(),"white_noise_ci":ci})

    @drawing
    def plot_kaplan_meier(self, durations, events, *, confidence_level=.95, line_width=2,
                          marker_size=7, width_height=(7.6,5), save_path=True,dpi=600):
        """单组右删失 Kaplan–Meier 生存估计；同一时刻事件先于删失。
        :param durations: 非负持续时间（同一单位）
        :param events: 1 事件，0 右删失；与 durations 同形
        :param confidence_level: Greenwood log-log 近似置信区间，None 不显示
        """
        t,e=_validated("plot_kaplan_meier",locals())
        times=np.unique(t); surv=[1.]; risk=[]; deaths=[]; censor=[]; lower=[1.]; upper=[1.]
        greenwood=0.; crit=None if confidence_level is None else norm.ppf((1+confidence_level)/2)
        for time in times:
            n=int(np.sum(t>=time)); d=int(np.sum((t==time)&(e==1))); c=int(np.sum((t==time)&(e==0)))
            risk.append(n); deaths.append(d); censor.append(c)
            s=surv[-1]*(1-d/n); surv.append(s)
            if d and n>d: greenwood+=d/(n*(n-d))
            if crit is not None:
                if 0<s<1:
                    se=np.sqrt(greenwood)/abs(np.log(s)); ll=np.log(-np.log(s))
                    lower.append(float(np.exp(-np.exp(ll+crit*se))))
                    upper.append(float(np.exp(-np.exp(ll-crit*se))))
                else: lower.append(float(s));upper.append(float(s))
        x=np.r_[0,times]; s=np.array(surv)
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        color=self.color_palette[0]
        if crit is not None:
            ax.fill_between(x,lower,upper,step="post",color=color,alpha=.16,label=f"{confidence_level:.0%} log-log CI")
        ax.step(x,s,where="post",color=color,lw=line_width,label="Kaplan–Meier")
        mask=np.array(censor)>0
        if mask.any():
            ax.scatter(times[mask],s[1:][mask],c=color,marker="+",s=marker_size**2,label="Right-censored",zorder=4)
        ax.set(xlabel=self.x_label or "Time",ylabel=self.y_label or "Survival probability",ylim=(-.025,1.04))
        ax.legend(loc="lower left")
        stats={"time":times.tolist(),"at_risk":risk,"events":deaths,"censored":censor,
               "survival":s[1:].tolist(),"lower":lower[1:] if crit is not None else None,
               "upper":upper[1:] if crit is not None else None}
        return _finish(self,"plot_kaplan_meier",save_path,dpi,stats)

    @drawing
    def plot_influence(self, leverage, residuals, cooks_distance, *, labels=None, annotate_top=3,
                       leverage_threshold=None, point_area=30, max_point_area=420,
                       width_height=(7.6,5), save_path=True,dpi=600):
        """回归影响图。输入已计算诊断量，不自行拟合。
        :param leverage: 帽子矩阵对角杠杆值，[0,1]
        :param residuals: 学生化残差（明确计算约定）
        :param cooks_distance: 非负 Cook 距离；用于气泡面积及标注选择
        :param labels: 每个样本的识别标签
        :param annotate_top: 注记最大的 Cook 距离的样本数
        :param leverage_threshold: 可选杠杆值参考阈值（不自动猜自由度）
        """
        h,r,c,labels=_validated("plot_influence",locals())
        area=point_area + (max_point_area-point_area)*c/max(c.max(),1e-300)
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        ax.axhline(0,color="#7c9298",lw=1)
        for level in [-2,2]: ax.axhline(level,color="#a39690",ls="--",lw=.9)
        if leverage_threshold is not None: ax.axvline(leverage_threshold,color="#a39690",ls="--",lw=.9)
        ax.scatter(h,r,s=area,color=self.color_palette[0],alpha=.7,edgecolors="white",lw=.7)
        selected=np.argsort(-c,kind="stable")[:annotate_top]
        for k in selected:
            offset = (-7, 6) if h[k] > np.quantile(h,.9) else (5,5)
            align = "right" if offset[0] < 0 else "left"
            ax.annotate(labels[k],(h[k],r[k]),xytext=offset,textcoords="offset points",ha=align,
                        fontsize=self.style.font.note)
        ax.margins(x=.12,y=.13)
        ax.set(xlabel=self.x_label or "Leverage",ylabel=self.y_label or "Studentized residual")
        return _finish(self,"plot_influence",save_path,dpi,{"annotated":selected.tolist(),"cooks_distance":c.tolist(),"point_areas":area.tolist()})

    @drawing
    def plot_contour_funnel(self, effect, standard_errors, *, null_effect=0., reference=None, point_area=34,
                            width_height=(7.4,5.4), save_path=True,dpi=600):
        """Meta 分析显著性分区漏斗图。按效应尺度上的双侧正态近似 P 值描绘区域。
        :param effect: 已计算效应量（例如 log OR）
        :param standard_errors: 正的标准误，非方差
        :param null_effect: 原假设的效应位置
        :param reference: 可选用户已计算总体效应；不自动汇总
        :param point_area: 数据点面积 pt²
        """
        x,se=_validated("plot_contour_funnel",locals())
        crit=[norm.ppf(.95),norm.ppf(.975),norm.ppf(.995)]
        top=se.max()*1.12
        y=np.linspace(0,top,220); span=max(np.max(np.abs(x-null_effect)),crit[-1]*top,1e-9)*1.08
        xmin,xmax=null_effect-span,null_effect+span
        if reference is not None:
            xmin=min(xmin,reference-.05*span);xmax=max(xmax,reference+.05*span)
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        ax.fill_betweenx(y,xmin,xmax,color="#c3d3d8",alpha=.7,label="P < .01")
        for c,color,label in [(crit[2],"#d9e4e3",".01 ≤ P < .05"),(crit[1],"#e8ded5",".05 ≤ P < .10"),(crit[0],"#fbfcfb","P ≥ .10")]:
            ax.fill_betweenx(y,null_effect-c*y,null_effect+c*y,color=color,label=label)
        ax.axvline(null_effect,color="#71838a",ls="--",lw=1.15)
        if reference is not None: ax.axvline(reference,color=self.color_palette[1%len(self.color_palette)],lw=1.5,label="Reference estimate")
        ax.scatter(x,se,s=point_area,color=self.color_palette[0],edgecolors="white",lw=.65,zorder=4)
        ax.set(xlabel=self.x_label or "Effect size",ylabel=self.y_label or "Standard error",xlim=(xmin,xmax),ylim=(top,0))
        ax._no_grid=True
        ax.legend(loc="upper right",fontsize=self.style.font.note)
        p=2*norm.sf(np.abs((x-null_effect)/se))
        return _finish(self,"plot_contour_funnel",save_path,dpi,{"normal_approximation_p":p.tolist(),"null_effect":float(null_effect)})

    @drawing
    def plot_functional_boxplot(self, x, samples, *, central_fraction=.5, fence_factor=1.5,
                                 line_width=2, width_height=(8,4.8), save_path=True,dpi=600):
        """函数型箱线图。按整条曲线修正带深度 MBD 排序，不是逐点分位数。
        :param x: 严格递增共同网格 (N,)，深度使用各采样点等权
        :param samples: (M,N)，每行一条完整函数
        :param central_fraction: 中央曲线比例（0-1，向上取整）
        :param fence_factor: 中央包络膨胀系数，用于判定整条曲线离群
        """
        x,y=_validated("plot_functional_boxplot",locals())
        n=len(y); total=n*(n-1)/2; depths=np.zeros(n)
        for i,row in enumerate(y):
            less=(y<row).sum(axis=0); greater=(y>row).sum(axis=0)
            depths[i]=np.mean((total-less*(less-1)/2-greater*(greater-1)/2)/total)
        order=np.argsort(-depths,kind="stable")
        center=order[:int(np.ceil(n*central_fraction))]
        lo,hi=y[center].min(axis=0),y[center].max(axis=0)
        margin=fence_factor*(hi-lo)
        out=np.any((y<lo-margin)|(y>hi+margin),axis=1)
        non=y[~out]; median=y[order[0]]
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        color=self.color_palette[0]
        ax.fill_between(x,non.min(axis=0),non.max(axis=0),color=color,alpha=.10,label="Non-outlying envelope")
        ax.fill_between(x,lo,hi,color=color,alpha=.36,label=f"Deepest {len(center)}/{n} curves")
        ax.plot(x,median,color=color,lw=line_width,label="Deepest curve")
        for j,row in enumerate(y[out]): ax.plot(x,row,color="#c1746b",ls="--",lw=1.1,alpha=.8,label="Outlying curves" if j==0 else None)
        ax.set(xlabel=self.x_label or "Domain",ylabel=self.y_label or "Function value")
        ax.legend(loc="best")
        return _finish(self,"plot_functional_boxplot",save_path,dpi,{"depth":depths.tolist(),"depth_order":order.tolist(),
                       "central_indices":center.tolist(),"outlier_indices":np.flatnonzero(out).tolist(),"median_index":int(order[0])})

    @drawing
    def plot_mosaic(self, values, *, row_labels=None, column_labels=None, annotate=True,
                    line_width=1, width_height=(8,5), save_path=True,dpi=600):
        """列联表马赛克。每矩形面积严格等于格频数/总频数，零格不绘制。
        :param values: 非负交叉频数 (R,C) 或 DataFrame
        :param row_labels: R 个首类别标签，DataFrame 默认 index
        :param column_labels: C 个次类别标签，DataFrame 默认 columns
        :param annotate: 是否在较大格内标注频数和总占比
        """
        a,rows,cols=_validated("plot_mosaic",locals())
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        total=a.sum(); x=0; ticks=[]; names=[]
        color=self.color_palette
        for i,row in enumerate(a):
            w=row.sum()/total
            if not w: continue
            ticks.append(x+w/2);names.append(rows[i]);y=0
            for j,value in enumerate(row):
                h=value/row.sum()
                if h:
                    ax.add_patch(Rectangle((x,y),w,h,facecolor=color[j%len(color)],alpha=.8,
                                           edgecolor="white",lw=line_width))
                    if annotate and w*h>=.04 and w>=.08 and h>=.1:
                        rgb = np.asarray(to_rgba(color[j%len(color)])[:3])*.8 + .2
                        luminance = np.sum(np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4) * [ .2126, .7152, .0722 ])
                        ink = "#182831" if luminance > .179 else "white"
                        ax.text(x+w/2,y+h/2,f"{value:g}\n{value/total:.1%}",ha="center",va="center",
                                fontsize=self.style.font.note,color=ink,weight="bold")
                y+=h
            x+=w
        ax.set(xlim=(0,1),ylim=(0,1),ylabel=self.y_label or "Within-row composition",xlabel=self.x_label or "Row categories")
        ax.set_xticks(ticks,names);ax.set_yticks([0,.25,.5,.75,1],["0%","25%","50%","75%","100%"]);ax._no_grid=True
        ax.legend(handles=[Patch(facecolor=color[j%len(color)],label=col,alpha=.8) for j,col in enumerate(cols)],
                  loc="upper center",bbox_to_anchor=(.5,1.14),ncols=min(4,len(cols)))
        return _finish(self,"plot_mosaic",save_path,dpi,{"row_totals":a.sum(axis=1).tolist(),"column_totals":a.sum(axis=0).tolist(),
                       "total":float(total),"cell_proportions":(a/total).tolist()})

    @drawing
    def plot_shap_waterfall(self, base_value, contributions, labels, *, sort=True, max_display=None,
                            output_label="Model output", width_height=(8,5.2), save_path=True,dpi=600):
        """单一样本 SHAP 加性贡献瀑布图。仅绘制已计算 SHAP 值，不计算解释。
        :param base_value: 该样本所在背景模型输出的基线
        :param contributions: 各特征有符号 SHAP 值，与基线同一输出尺度
        :param labels: 特征名称，一个值对应一个名称
        :param sort: 按绝对贡献降序（不改变加性结果）
        :param max_display: 最多显示项数（正整数），超出的贡献合成一项保留总和；超过特征数则全部显示
        :param output_label: 输出尺度说明，如 log odds 或 measured units
        """
        base,c,names=_validated("plot_shap_waterfall",locals())
        order=np.argsort(-np.abs(c),kind="stable") if sort else np.arange(len(c))
        c=c[order]; names=[names[i] for i in order]
        if max_display is not None and max_display<len(c):
            k=max_display-1;other=float(c[k:].sum());names=names[:k]+[f"Other {len(c)-k} features"];c=np.r_[c[:k],other]
        cumulative=np.r_[base,base+np.cumsum(c)]
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        red="#bd6d62"; blue="#4c8fa3"
        for i,(start,end,delta) in enumerate(zip(cumulative[:-1],cumulative[1:],c)):
            ax.barh(i,abs(delta),left=min(start,end),height=.58,color=red if delta>=0 else blue,alpha=.9)
            if i+1<len(c): ax.plot([end,end],[i+.29,i+1-.29],color="#8b9697",lw=.8,ls=":")
            ax.annotate(f"{delta:+.3g}",(end,i),xytext=(5 if delta>=0 else -5,0),textcoords="offset points",
                        ha="left" if delta>=0 else "right",va="center",fontsize=self.style.font.note)
        ax.axvline(base,color="#87989a",ls="--",lw=1,label=f"Base {base:.3g}")
        ax.axvline(cumulative[-1],color="#234858",lw=1.4,label=f"Output {cumulative[-1]:.3g}")
        ax.set_yticks(range(len(c)),names);ax.invert_yaxis();ax.margins(x=.20)
        ax.set(xlabel=self.x_label or output_label,ylabel=self.y_label or "")
        ax.legend(loc="upper center",bbox_to_anchor=(.5,1.12),ncols=2)
        return _finish(self,"plot_shap_waterfall",save_path,dpi,{"base_value":base,"output":float(cumulative[-1]),
                       "labels":names,"contributions":c.tolist(),"cumulative":cumulative.tolist()})

    @drawing
    def plot_det(self, y_true, y_score, *, positive=1,line_width=2,width_height=(6.7,5.4),save_path=True,dpi=600):
        """检测错误权衡曲线（DET）。横轴误报率，纵轴漏报率，正态分位数坐标。
        :param y_true: 二分类真实标签
        :param y_score: 正类分数，越大越支持正类
        :param positive: 正类标签
        """
        y,s=_validated("plot_det",locals())
        fp,fn,threshold=det_curve(y,s,pos_label=1)
        # 0/1 在正态分位轴为无穷；仅显示量化分辨率界限，统计值保留真实端点。
        eps_x=min(.25,.5/np.sum(y==0));eps_y=min(.25,.5/np.sum(y==1))
        a=norm.ppf(np.clip(fp,eps_x,1-eps_x));b=norm.ppf(np.clip(fn,eps_y,1-eps_y))
        fig,ax=plt.subplots(figsize=width_height,layout="constrained")
        ax.plot(a,b,color=self.color_palette[0],lw=line_width,marker="o" if len(a)==1 else None)
        ticks=np.array([.001,.01,.05,.1,.2,.5,.8,.9,.95,.99,.999])
        for axis,coord,eps in [(ax.xaxis,a,eps_x),(ax.yaxis,b,eps_y)]:
            low=min(coord.min(),norm.ppf(eps));high=max(coord.max(),norm.ppf(1-eps))
            if low==high:low-=.5;high+=.5
            valid=(norm.ppf(ticks)>=low)&(norm.ppf(ticks)<=high)
            axis.set_ticks(norm.ppf(ticks[valid]),[f"{100*v:g}" for v in ticks[valid]])
            if axis is ax.xaxis: ax.set_xlim(low-.07,high+.07)
            else: ax.set_ylim(low-.07,high+.07)
        ax.set(xlabel=self.x_label or "False positive rate (%)",ylabel=self.y_label or "False negative rate (%)")
        return _finish(self,"plot_det",save_path,dpi,{"fpr":fp.tolist(),"fnr":fn.tolist(),
                       "thresholds":[float(v) if np.isfinite(v) else None for v in threshold],
                       "display_epsilon_x":float(eps_x),"display_epsilon_y":float(eps_y)})
