"""样本分布、统计诊断与区间比较。"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from ...core.base import PlotBase, drawing
from ...styles.config import restore_backend_frame


class MatrixInference(PlotBase):
    """绘图入口 plot_correlation。数据格式与同名示例一致。"""

    @drawing
    def plot_correlation(
        self,
        data,
        *,
        method="pearson",
        triangle="lower",
        annotate=True,
        fmt=".2f",
        cmap="RdBu_r",
        square=True,
        min_periods=2,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """数值列相关矩阵。按变量对排除缺失值，颜色固定在 −1 到 1。

        参数说明，默认值见签名。
        :param data: 每列一个变量的数值表
        :param method: 相关系数或聚类的计算方法
        :param triangle: 显示上三角、下三角或完整矩阵
        :param annotate: 是否显示每个单元的数值
        :param fmt: 数值显示模板，柱标签使用百分号格式
        :param cmap: 连续数值的颜色映射名称
        :param square: 单元格是否为正方形
        :param min_periods: 计算窗口所需最少观测数
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        corr = pd.DataFrame(data).corr(method=method, numeric_only=True, min_periods=min_periods)
        mask = {
            "lower": np.triu(np.ones(corr.shape, bool), 1),
            "upper": np.tril(np.ones(corr.shape, bool), -1),
            "full": None,
        }[triangle]
        sns.heatmap(corr, mask=mask, annot=annotate, fmt=fmt, cmap=cmap, square=square, vmin=-1, vmax=1, ax=ax)
        restore_backend_frame(ax, self.style.frame)
        self._save(save_path, "plot_correlation.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_shap_summary(
        self, features, shap_values, *, columns=None, sort=True, point_area=14,
        alpha=.78, colormap="coolwarm", colorbar_label="Feature value", line_width=1,
        width_height=(9, 5.5), save_path=True, dpi=600,
    ):
        """SHAP 特征重要性总览。按列归一化特征值，分箱堆点展示贡献密度。

        :param features: 原始特征矩阵
        :param shap_values: 同行同列的 SHAP 贡献
        :param columns: 特征名，默认读取表头
        :param sort: 按平均绝对贡献降序
        """
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        x, s = np.asarray(features, float), np.asarray(shap_values, float)
        if columns is None:
            columns = getattr(features, "columns", range(1, x.shape[1] + 1))
        importance = np.abs(s).mean(axis=0)
        order = np.argsort(-importance, kind="stable") if sort else np.arange(x.shape[1])
        ax.axvline(0, color=self.style.frame.color, lw=line_width, zorder=1)
        for row, j in enumerate(order):
            values = x[:, j]
            span = np.ptp(values)
            c = (values - values.min()) / span if span else np.full(len(x), .5)
            # 同一横向区间内对称堆叠。仅改变纵向位置，保留原始贡献值。
            bins = np.histogram_bin_edges(s[:, j], bins=48)
            groups = np.searchsorted(bins[1:-1], s[:, j])
            offsets = np.zeros(len(x))
            for k in np.unique(groups):
                idx = np.flatnonzero(groups == k)
                offsets[idx] = np.arange(len(idx)) - (len(idx) - 1) / 2
            offsets *= .38 / max(4, abs(offsets).max())
            dots = ax.scatter(s[:, j], row + offsets, c=c, vmin=0, vmax=1, cmap=colormap,
                              s=point_area, alpha=alpha, linewidths=0, zorder=2)
        names = list(columns)
        ax.set_yticks(range(len(order)), [f"{names[j]}   {importance[j]:.2f}" for j in order])
        ax.set(ylim=(len(order) - .55, -.45), xlabel=self.x_label or "SHAP", ylabel=self.y_label or "Mean |SHAP|")
        bar = fig.colorbar(dots, ax=ax, label=colorbar_label, pad=.03, aspect=32)
        bar.set_ticks([0, 1], labels=["低", "高"])
        self._save(save_path, "plot_shap_summary.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_interaction_matrix(
        self, values, *, columns=None, max_point_area=900, colormap="YlGnBu",
        colorbar_label="Mean |interaction|", show_values=True, fmt="{:.2f}",
        width_height=(8, 6), save_path=True, dpi=600,
    ):
        """交互作用强度气泡图。下三角显示气泡，上三角标值，排除主效应，面积与强度成正比。

        :param values: 对称非负强度矩阵，或逐样本对称交互张量
        :param columns: 特征名称
        :param max_point_area: 最强交互的气泡面积，单位 pt²
        :param fmt: 数值格式
        """
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        a = np.asarray(values, float)
        if a.ndim == 3:
            a = np.abs(a).mean(axis=0)
        names = list(columns if columns is not None else getattr(values, "columns", range(1, len(a) + 1)))
        i, j = np.tril_indices(len(a), -1)
        intensity = a[i, j]
        peak = intensity.max()
        ax._no_grid = True
        ax.set_aspect("equal")
        ax.scatter(j, i, s=max_point_area * intensity / (peak or 1), c=intensity,
                   cmap=colormap, vmin=0, vmax=peak or 1, linewidths=0)
        if peak:
            fig.colorbar(ax.collections[-1], ax=ax, label=colorbar_label, shrink=.82, pad=.035)
        for k in range(len(a)):
            ax.text(k, k, "—", ha="center", va="center", color="#9bafba")
        if show_values:
            for r, c, value in zip(i, j, intensity):
                ax.text(r, c, fmt.format(value), ha="center", va="center",
                        color=self.style.font.color, fontsize=self.style.font.note,
                        bbox=dict(facecolor="white", alpha=.88, edgecolor="none", pad=1))
        ax.set_xticks(range(len(a)), names)
        ax.set_yticks(range(len(a)), names)
        ax.set(xlim=(-.55, len(a) - .45), ylim=(len(a) - .45, -.55))
        self._save(save_path, "plot_interaction_matrix.png", dpi)
        self._finish()
        return fig
