"""连续观测、区间、不确定性与组合版式。"""

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from ...core.base import PlotBase, drawing


class UncertaintySeries(PlotBase):
    """绘图入口 plot_errorbar、plot_band、plot_mean_ci。数据格式与同名示例一致。"""

    @drawing
    def plot_errorbar(
        self,
        x,
        y,
        *,
        yerr=None,
        xerr=None,
        marker="o",
        size=6,
        capsize=4,
        capthick=1.2,
        linewidth=1.8,
        elinewidth=1.1,
        ecolor=None,
        linestyle="-",
        every=1,
        hollow=True,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """误差棒。误差可为标量、长度 N 数组或上下误差组成的 2×N 数组。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param yerr: 纵向误差幅度，非对称时依次给下误差和上误差
        :param xerr: 横向误差幅度，与 yerr 结构一致
        :param marker: 数据点的标记形状
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param capsize: 误差棒端帽长度，单位 pt
        :param capthick: 端帽粗细，单位 pt
        :param linewidth: 图形主体的线宽，单位 pt
        :param elinewidth: 误差棒线宽，单位 pt
        :param ecolor: 误差棒颜色
        :param linestyle: 连线样式，虚线可用双连字符
        :param every: 每隔多少个样本绘制一次误差
        :param hollow: 是否使用白色填充的空心点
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
        ax.errorbar(
            x,
            y,
            yerr=yerr,
            xerr=xerr,
            fmt=marker,
            ms=size,
            mfc="white" if hollow else color,
            mec=color,
            color=color,
            capsize=capsize,
            capthick=capthick,
            lw=linewidth,
            elinewidth=elinewidth,
            ecolor=ecolor,
            ls=linestyle,
            errorevery=every,
        )
        self._save(save_path, "plot_errorbar.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_band(
        self,
        x,
        y,
        lower,
        upper,
        *,
        alpha=0.22,
        linewidth=2,
        where=None,
        interpolate=True,
        step=None,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """区间带。上下界为实际坐标，可按布尔掩码局部填充。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param lower: 区间下端点，使用原始量纲
        :param upper: 区间上端点，使用原始量纲
        :param alpha: 不透明度，0 全透明，1 不透明
        :param linewidth: 图形主体的线宽，单位 pt
        :param where: 阶梯跳转方向或区间带的布尔掩码
        :param interpolate: 是否求出边界交点后再填充
        :param step: 填充采用的阶梯方向，None 表示连续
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
        ax.fill_between(x, lower, upper, where=where, interpolate=interpolate, step=step, color=color, alpha=alpha)
        ax.plot(x, y, color=color, lw=linewidth)
        self._save(save_path, "plot_band.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_mean_ci(
        self,
        x,
        samples,
        *,
        confidence=0.95,
        alpha=0.22,
        marker="o",
        linewidth=2,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """重复测量均值与双侧 t 置信区间。每行为一次独立重复，各列对应 x。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param samples: 二维重复观测，列与横坐标对齐
        :param confidence: 置信水平，均值区间用比例，回归图用百分数
        :param alpha: 不透明度，0 全透明，1 不透明
        :param marker: 数据点的标记形状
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
        # Student t interval for the mean. 使用标准误，不能用标准差代替。
        a = np.asarray(samples, float)
        if a.ndim != 2 or len(a) < 2 or not 0 < confidence < 1:
            raise ValueError("至少两行观测，置信度在 0 与 1 之间")
        mean = a.mean(axis=0)
        half = stats.sem(a, axis=0) * stats.t.ppf((1 + confidence) / 2, len(a) - 1)
        ax.fill_between(x, mean - half, mean + half, alpha=alpha, color=color)
        ax.plot(x, mean, marker=marker, lw=linewidth, color=color)
        self._save(save_path, "plot_mean_ci.png", dpi)
        self._finish()
        return fig
