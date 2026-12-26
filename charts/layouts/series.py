"""连续观测、区间、不确定性与组合版式。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class LayoutsSeries(PlotBase):
    """绘图入口 plot_dual_axis、plot_panels、plot_inset。数据格式与同名示例一致。"""

    @drawing
    def plot_dual_axis(
        self,
        x,
        left,
        right,
        *,
        left_kind="bar",
        line_width=2,
        marker_size=6,
        left_label="Left",
        right_label="Right",
        right_color="#ae4438",
        bar_width=0.6,
        right_limits=None,
        alpha=0.78,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """双纵轴柱线或双折线图。两组数据共用横坐标，左右单位独立。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param left: 左轴系列
        :param left_kind: 左轴形状，bar 或 line
        :param line_width: 曲线线宽，pt
        :param marker_size: 折线标记直径，pt
        :param right: 右轴折线系列
        :param left_label: 左纵轴的量名与单位
        :param right_label: 右纵轴的量名与单位
        :param right_color: 右侧曲线与刻度颜色
        :param bar_width: 柱宽，使用横轴数据单位
        :param right_limits: 右纵轴上下限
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
        if left_kind == "line":
            ax.plot(x, left, "s-", color=color, alpha=alpha, lw=line_width, ms=marker_size)
        else:
            ax.bar(x, left, width=bar_width, color=color, alpha=alpha)
        ax.set_ylabel(left_label)
        other = ax.twinx()
        other._overlay = True
        other.plot(x, right, "o-", color=right_color, lw=line_width, ms=marker_size)
        other.set_ylabel(right_label)
        other.tick_params(axis="y", labelcolor=right_color)
        if right_limits:
            other.set_ylim(*right_limits)
        self._save(save_path, "plot_dual_axis.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_panels(
        self,
        x,
        values,
        *,
        titles=None,
        columns=2,
        sharex=True,
        sharey=False,
        errors=None,
        marker="o",
        capsize=3,
        width_height=(10, 7),
        save_path=True,
        dpi=600,
    ):
        """多面板图。每行一个子图，可附同形误差数组。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param titles: 各面板标题，按先行后列排列
        :param columns: 子图列数或矩阵列标签，曲面图中为列采样上限
        :param sharex: 是否共享横轴刻度和范围
        :param sharey: 是否共享纵轴刻度和范围
        :param errors: 与数据同形的误差数组
        :param marker: 数据点的标记形状
        :param capsize: 误差棒端帽长度，单位 pt
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        fig._panels = True
        rows = int(np.ceil(len(values) / columns))
        axes = fig.subplots(rows, columns, squeeze=False, sharex=sharex, sharey=sharey)
        for i, a in enumerate(axes.flat):
            if i >= len(values):
                a.remove()
                continue
            a.errorbar(
                x,
                values[i],
                yerr=None if errors is None else errors[i],
                marker=marker,
                capsize=capsize,
                color=self.color_palette[i % len(self.color_palette)],
            )
            a.set_title(f"({chr(97 + i)}) " + (titles[i] if titles else ""), loc="left")
            a.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        self._save(save_path, "plot_panels.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_inset(
        self,
        x,
        y,
        *,
        xlim,
        ylim,
        bounds=(0.09, 0.55, 0.36, 0.36),
        edge="#6f4541",
        linewidth=1.8,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """局部放大图。bounds 按主图宽高比例定位，xlim 和 ylim 用数据单位。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param xlim: 放大区域的横坐标范围
        :param ylim: 放大区域的纵坐标范围
        :param bounds: 插图左、下、宽、高，使用主图比例
        :param edge: 放大框边缘色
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
        ax.plot(x, y, color=color, lw=linewidth)
        sub = ax.inset_axes(bounds, xlim=xlim, ylim=ylim)
        sub.plot(x, y, color=color, lw=linewidth)
        sub.tick_params(direction="in", top=True, right=True)
        ax.indicate_inset_zoom(sub, edgecolor=edge)
        self._save(save_path, "plot_inset.png", dpi)
        self._finish()
        return fig
