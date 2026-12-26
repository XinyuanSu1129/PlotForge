"""分类比较与组成。"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ...core.base import PlotBase, drawing


class ComparisonComparison(PlotBase):
    """绘图入口 plot_grouped_bar、plot_stacked_bar、plot_lollipop、plot_dumbbell、plot_waterfall、plot_timeline、plot_count。数据格式与同名示例一致。"""

    @drawing
    def plot_grouped_bar(
        self,
        labels,
        values,
        *,
        series=None,
        errors=None,
        width=0.8,
        capsize=3,
        horizontal=False,
        show_values=False,
        fmt="%.1f",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """分组柱图。每行一组，每列对应一个标签。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param series: 系列名或按名称组织的系列字典
        :param errors: 与数据同形的误差数组
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param capsize: 误差棒端帽长度，单位 pt
        :param horizontal: 是否切换成横向排列
        :param show_values: 是否显示数值标注
        :param fmt: 数值显示模板，柱标签使用百分号格式
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        n = len(values)
        pos = np.arange(len(labels))
        for i, v in enumerate(values):
            loc = pos + (i - (n - 1) / 2) * width / n
            kw = dict(label=series[i] if series else None, capsize=capsize)
            err = None if errors is None else errors[i]
            bars = (
                ax.barh(loc, v, height=width / n, xerr=err, **kw)
                if horizontal
                else ax.bar(loc, v, width=width / n, yerr=err, **kw)
            )
            if show_values:
                ax.bar_label(bars, fmt=fmt, padding=3)
        (ax.set_yticks if horizontal else ax.set_xticks)(pos, labels)
        if series:
            ax.legend()
        self._save(save_path, "plot_grouped_bar.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_stacked_bar(
        self,
        labels,
        values,
        *,
        series=None,
        width=0.68,
        normalize=False,
        horizontal=False,
        edgecolor="white",
        linewidth=0.8,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """堆叠柱图。正负值分别累加，归一化模式仅接受非负数。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param series: 系列名或按名称组织的系列字典
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param normalize: 是否转为占比；混淆矩阵可选 true、pred、all
        :param horizontal: 是否切换成横向排列
        :param edgecolor: 图元边界颜色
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
        a = np.asarray(values, float)
        if normalize:
            if np.any(a < 0) or np.any(a.sum(axis=0) == 0):
                raise ValueError("无法将负数或零和列归一化")
            a = a / a.sum(axis=0)
        pos = np.zeros(len(labels))
        neg = pos.copy()
        for i, v in enumerate(a):
            start = np.where(v >= 0, pos, neg)
            kw = dict(label=series[i] if series else None, edgecolor=edgecolor, linewidth=linewidth)
            if horizontal:
                ax.barh(labels, v, height=width, left=start, **kw)
            else:
                ax.bar(labels, v, width=width, bottom=start, **kw)
            pos += v.clip(min=0)
            neg += v.clip(max=0)
        if series:
            ax.legend()
        self._save(save_path, "plot_stacked_bar.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_lollipop(
        self,
        labels,
        values,
        *,
        baseline=0,
        size=80,
        linewidth=1.7,
        sort=True,
        show_values=True,
        fmt="{:.1f}",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """水平棒棒糖图。排序时同步移动标签。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param baseline: 基线位置或堆叠算法，精确率图中控制基准线
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param linewidth: 图形主体的线宽，单位 pt
        :param sort: 是否按数值从小到大排列
        :param show_values: 是否显示数值标注
        :param fmt: 数值显示模板，柱标签使用百分号格式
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
        order = np.argsort(values) if sort else np.arange(len(values))
        y = np.arange(len(values))
        x = np.asarray(values)[order]
        ax.hlines(y, baseline, x, color=color, lw=linewidth)
        ax.scatter(x, y, s=size, color=color, zorder=3)
        ax.set_yticks(y, np.asarray(labels)[order])
        if show_values:
            for j, v in enumerate(x):
                ax.annotate(fmt.format(v), (v, j), xytext=(8, 0), textcoords="offset points", va="center")
        ax.margins(x=0.14, y=0.12)
        self._save(save_path, "plot_lollipop.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_dumbbell(
        self,
        labels,
        before,
        after,
        *,
        series=("Before", "After"),
        size=70,
        link="#858585",
        linewidth=2,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """哑铃图。在同一行连接成对观测。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param before: 配对观测的初始值
        :param after: 配对观测的结束值
        :param series: 系列名或按名称组织的系列字典
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param link: 配对连接线色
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
        ax.hlines(labels, before, after, color=link, lw=linewidth)
        for v, name in zip((before, after), series):
            ax.scatter(v, labels, s=size, label=name, zorder=3)
        ax.margins(y=0.18)
        ax.legend()
        self._save(save_path, "plot_dumbbell.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_waterfall(
        self,
        labels,
        changes,
        *,
        total_label="Total",
        negative="#b04940",
        total_color="#55775a",
        width=0.7,
        show_values=True,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """瀑布图。输入为各阶段增量，末列自动求和。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param changes: 各阶段增减量，下降用负数
        :param total_label: 最后一列总计名称，None 省略
        :param negative: 负增量填充色
        :param total_color: 合计柱颜色
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param show_values: 是否显示数值标注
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
        ends = np.cumsum(changes)
        starts = np.r_[0, ends[:-1]]
        bars = ax.bar(
            labels, changes, bottom=starts, width=width, color=[color if v >= 0 else negative for v in changes]
        )
        if show_values:
            ax.bar_label(bars, label_type="center", color="white")
        if total_label:
            ax.bar([total_label], ends[-1], width=width, color=total_color)
        ax.axhline(0, color="#444444", lw=0.9)
        self._save(save_path, "plot_waterfall.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_timeline(
        self,
        labels,
        start,
        end,
        *,
        height=0.58,
        progress=None,
        remaining="#c5d1dc",
        today=None,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """区间进度图。起止点使用同一数值单位，完成比例介于 0 到 1。

        参数说明，默认值见签名。
        :param labels: 按起始顺序列出的阶段名
        :param start: 每个阶段的起点
        :param end: 每个阶段的终点
        :param height: 条形高度，使用类别间距单位
        :param progress: 各阶段完成比例，介于 0 与 1 之间
        :param remaining: 未完成部分的底色
        :param today: 参考线位置，与起止点同单位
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
        widths = np.asarray(end) - np.asarray(start)
        if np.any(widths < 0):
            raise ValueError("结束时间早于开始时间")
        if progress is not None:
            if np.any((np.asarray(progress) < 0) | (np.asarray(progress) > 1)):
                raise ValueError("进度必须在 0 与 1 之间")
            ax.barh(labels, widths, left=start, height=height, color=remaining)
            widths = widths * progress
        ax.barh(labels, widths, left=start, height=height, color=color)
        if today is not None:
            ax.axvline(today, ls="--", color="#ad4b43")
        ax.invert_yaxis()
        self._save(save_path, "plot_timeline.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_count(
        self,
        categories,
        *,
        order=None,
        normalize=False,
        horizontal=False,
        dropna=True,
        width=0.68,
        show_values=True,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """单个分类变量的频数或频率。直接输入逐条观测，不用预先计数。

        参数说明，默认值见签名。
        :param categories: 每条记录的类别，不需要提前计数
        :param order: 拟合多项式阶数
        :param normalize: 是否转为占比；混淆矩阵可选 true、pred、all
        :param horizontal: 是否切换成横向排列
        :param dropna: 是否忽略缺失值
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param show_values: 是否显示数值标注
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # Count before rendering. 同名类别自动汇总，缺失值可保留成一组。
        counts = pd.Series(categories).value_counts(normalize=normalize, dropna=dropna)
        if order is not None:
            counts = counts.reindex(order, fill_value=0)
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        names = counts.index.astype(str)
        if horizontal:
            bars = ax.barh(names, counts.values, height=width)
        else:
            bars = ax.bar(names, counts.values, width=width)
        if show_values:
            ax.bar_label(bars, fmt="{:.1%}" if normalize else "%d", padding=3)
            ax.margins(**({"x": 0.18} if horizontal else {"y": 0.18}))
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        self._save(save_path, "plot_count.png", dpi)
        self._finish()
        return fig
