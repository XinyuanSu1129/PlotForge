"""样本分布、统计诊断与区间比较。"""

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from ...core.base import PlotBase, drawing


class DistributionInference(PlotBase):
    """绘图入口 plot_histogram、plot_kde、plot_ecdf、plot_strip、plot_raincloud。数据格式与同名示例一致。"""

    @drawing
    def plot_histogram(
        self,
        values,
        *,
        bins="auto",
        density=False,
        cumulative=False,
        range_=None,
        weights=None,
        alpha=0.82,
        edgecolor="white",
        orientation="vertical",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """一维直方图。可指定分箱边界、样本权重和累计方向。

        参数说明，默认值见签名。
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param bins: 分箱数、边界或分箱算法
        :param density: 概率密度开关，流线图中为布线密度
        :param cumulative: 是否累计计数
        :param range_: 直方图的统计区间
        :param weights: 每个观测的相对权重
        :param alpha: 不透明度，0 全透明，1 不透明
        :param edgecolor: 图元边界颜色
        :param orientation: vertical 为纵向，horizontal 为横向
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        color = self.color_palette[0]
        ax.hist(
            values,
            bins=bins,
            density=density,
            cumulative=cumulative,
            range=range_,
            weights=weights,
            alpha=alpha,
            color=color,
            edgecolor=edgecolor,
            orientation=orientation,
        )
        self._save(save_path, "plot_histogram.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_kde(
        self,
        values,
        *,
        bandwidth=None,
        weights=None,
        points=400,
        cut=3,
        fill=True,
        alpha=0.25,
        linewidth=2,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """高斯核密度。cut 决定核支持范围向两端延伸多少个核标准差。

        参数说明，默认值见签名。
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param bandwidth: 核密度带宽因子或规则
        :param weights: 每个观测的相对权重
        :param points: 求值网格点数，二维密度图中控制样本叠加
        :param cut: 密度曲线两端延展的核标准差倍数
        :param fill: 是否填充曲线下方或等密度区域
        :param alpha: 不透明度，0 全透明，1 不透明
        :param linewidth: 图形主体的线宽，单位 pt
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        color = self.color_palette[0]
        kernel = stats.gaussian_kde(values, bw_method=bandwidth, weights=weights)
        pad = np.sqrt(kernel.covariance[0, 0]) * cut
        x = np.linspace(min(values) - pad, max(values) + pad, points)
        d = kernel(x)
        ax.plot(x, d, color=color, lw=linewidth)
        if fill:
            ax.fill_between(x, 0, d, color=color, alpha=alpha)
        self._save(save_path, "plot_kde.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_ecdf(
        self,
        values,
        *,
        complement=False,
        weights=None,
        linewidth=2,
        marker=None,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """加权经验分布函数。相同观测值合并为一次跳跃。

        参数说明，默认值见签名。
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param complement: 是否绘制互补概率
        :param weights: 每个观测的相对权重
        :param linewidth: 图形主体的线宽，单位 pt
        :param marker: 数据点的标记形状
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        color = self.color_palette[0]
        v, idx = np.unique(values, return_inverse=True)
        w = np.ones(len(values)) if weights is None else np.asarray(weights)
        if min(w) < 0 or w.sum() <= 0:
            raise ValueError("权重非负且合计大于零")
        p = np.cumsum(np.bincount(idx, weights=w)) / w.sum()
        ax.step(
            np.r_[v[0], v],
            np.r_[1, 1 - p] if complement else np.r_[0, p],
            where="post",
            lw=linewidth,
            marker=marker,
            color=color,
        )
        self._save(save_path, "plot_ecdf.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_strip(
        self,
        groups,
        *,
        jitter=0.18,
        seed=42,
        size=30,
        alpha=0.72,
        mean=True,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """分组抖动散点。字典键为类别，值为一维样本。

        参数说明，默认值见签名。
        :param groups: 类别到样本向量的字典
        :param jitter: 抖动的横向幅度
        :param seed: 随机种子，固定后可复现
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param alpha: 不透明度，0 全透明，1 不透明
        :param mean: 是否标记平均值，正态图中为均值
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        rng = np.random.default_rng(seed)
        for i, (name, v) in enumerate(groups.items()):
            ax.scatter(i + rng.uniform(-jitter, jitter, len(v)), v, s=size, alpha=alpha)
            if mean:
                ax.hlines(np.mean(v), i - 0.25, i + 0.25, color="#262626", lw=2)
        ax.set_xticks(range(len(groups)), groups.keys())
        ax.set_xlim(-0.5, len(groups) - 0.5)
        self._save(save_path, "plot_strip.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_raincloud(
        self,
        groups,
        *,
        width=0.68,
        jitter=0.13,
        seed=42,
        alpha=0.52,
        size=14,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """雨云图。半小提琴展示分布，箱体展示四分位数，散点保留每条观测。

        参数说明，默认值见签名。
        :param groups: 类别到样本向量的字典
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param jitter: 抖动的横向幅度
        :param seed: 随机种子，固定后可复现
        :param alpha: 不透明度，0 全透明，1 不透明
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        rng = np.random.default_rng(seed)
        for i, v in enumerate(groups.values()):
            c = self.color_palette[i % len(self.color_palette)]
            parts = ax.violinplot(v, positions=[i], widths=width, showextrema=False, side="low")
            parts["bodies"][0].set(facecolor=c, alpha=alpha)
            ax.boxplot(v, positions=[i], widths=0.1, showfliers=False, manage_ticks=False)
            ax.scatter(i + rng.uniform(0.09, 0.09 + jitter, len(v)), v, color=c, s=size, alpha=alpha)
        ax.set_xticks(range(len(groups)), groups.keys())
        ax.set_xlim(-0.5, len(groups) - 0.5)
        self._save(save_path, "plot_raincloud.png", dpi)
        self._finish()
        return fig
