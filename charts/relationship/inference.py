"""样本分布、统计诊断与区间比较。"""

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

from ...core.base import PlotBase, drawing


class RelationshipInference(PlotBase):
    """绘图入口 plot_hexbin、plot_density2d、plot_regression。数据格式与同名示例一致。"""

    @drawing
    def plot_hexbin(
        self,
        x,
        y,
        *,
        gridsize=30,
        mincnt=1,
        bins=None,
        cmap="YlGnBu",
        bar_label="Count",
        values=None,
        reduce=np.mean,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """六边形分箱。可统计频数或聚合第三变量。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param gridsize: 横向六边形分箱数量
        :param mincnt: 每个单元显示所需的最少样本数
        :param bins: 分箱数、边界或分箱算法
        :param cmap: 连续数值的颜色映射名称
        :param bar_label: 色条的量名与单位
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param reduce: 第三变量在格内的汇总函数
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        h = ax.hexbin(
            x, y, C=values, gridsize=gridsize, mincnt=mincnt, bins=bins, cmap=cmap, reduce_C_function=reduce
        )
        fig.colorbar(h, ax=ax, label=bar_label)
        self._save(save_path, "plot_hexbin.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_density2d(
        self,
        x,
        y,
        *,
        levels=9,
        fill=True,
        cmap="Blues",
        threshold=0.05,
        bw_adjust=1,
        points=False,
        alpha=0.8,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """双变量核密度等值线，可叠加原始样本。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param levels: 等值线层数或阈值序列
        :param fill: 是否填充曲线下方或等密度区域
        :param cmap: 连续数值的颜色映射名称
        :param threshold: 密度截断值，帕累托图中为累计百分数
        :param bw_adjust: 带宽乘数，越大越平滑
        :param points: 求值网格点数，二维密度图中控制样本叠加
        :param alpha: 不透明度，0 全透明，1 不透明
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
        sns.kdeplot(
            x=x,
            y=y,
            levels=levels,
            fill=fill,
            cmap=cmap,
            thresh=threshold,
            bw_adjust=bw_adjust,
            alpha=alpha,
            ax=ax,
        )
        if points:
            ax.scatter(x, y, s=8, color=color, alpha=0.28)
        self._save(save_path, "plot_density2d.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_regression(
        self,
        x,
        y,
        *,
        order=1,
        confidence=95,
        bootstrap=1000,
        seed=42,
        size=30,
        alpha=0.65,
        line_color="#ae493b",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """多项式趋势与自助法置信带。固定随机种子便于复现。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param order: 拟合多项式阶数
        :param confidence: 置信水平，均值区间用比例，回归图用百分数
        :param bootstrap: 自助重采样次数
        :param seed: 随机种子，固定后可复现
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param alpha: 不透明度，0 全透明，1 不透明
        :param line_color: 曲线颜色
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
        sns.regplot(
            x=np.asarray(x),
            y=np.asarray(y),
            order=order,
            ci=confidence,
            n_boot=bootstrap,
            seed=seed,
            ax=ax,
            color=color,
            scatter_kws=dict(s=size, alpha=alpha),
            line_kws=dict(color=line_color),
        )
        self._save(save_path, "plot_regression.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_dependence(
        self, x, y, *, color_values=None, colormap="viridis", colorbar_label="",
        point_area=26, alpha=.72, bins=0, line_color="#253954", line_width=2,
        width_height=(8, 5), save_path=True, dpi=600,
    ):
        """单特征依赖图。可用第二特征着色，并显式开启等宽分箱中位线。

        :param x: 特征原值
        :param y: 对应的模型贡献
        :param color_values: 同一样本的另一特征
        :param bins: 分箱数，0 关闭，空箱断线
        """
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        x, y = np.asarray(x, float), np.asarray(y, float)
        ax.axhline(0, color=self.style.frame.color, lw=.8, ls="--")
        colors = dict(color=self.color_palette[0]) if color_values is None else dict(c=color_values, cmap=colormap)
        dots = ax.scatter(x, y, s=point_area, alpha=alpha, linewidths=0, **colors)
        if color_values is not None:
            fig.colorbar(dots, ax=ax, label=colorbar_label)
        if bins:
            from scipy.stats import binned_statistic

            medians, edges, _ = binned_statistic(x, y, statistic="median", bins=bins)
            ax.plot((edges[1:] + edges[:-1]) / 2, medians, color=line_color, lw=line_width, label="分箱中位数")
            ax.legend()
        ax.set(xlabel=self.x_label or "Feature", ylabel=self.y_label or "SHAP")
        self._save(save_path, "plot_dependence.png", dpi)
        self._finish()
        return fig
