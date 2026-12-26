"""样本分布、统计诊断与区间比较。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class ComparisonInference(PlotBase):
    """绘图入口 plot_pareto。数据格式与同名示例一致。"""

    @drawing
    def plot_pareto(
        self,
        labels,
        values,
        *,
        threshold=80,
        width=0.68,
        line_color="#af4c44",
        marker="o",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """帕累托图。降序排列频数并叠加累计百分比。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param threshold: 密度截断值，帕累托图中为累计百分数
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param line_color: 曲线颜色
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
        v = np.asarray(values)
        if v.min() < 0 or v.sum() <= 0:
            raise ValueError("频数需非负且合计大于零")
        order = np.argsort(-v)
        ax.bar(np.asarray(labels)[order], v[order], width=width, color=color)
        right = ax.twinx()
        right._overlay = True
        right.plot(np.arange(len(v)), 100 * v[order].cumsum() / v.sum(), color=line_color, marker=marker)
        right.set(ylim=(0, 105), ylabel="Cumulative (%)")
        if threshold is not None:
            right.axhline(threshold, ls="--", color=line_color, lw=1)
        self._save(save_path, "plot_pareto.png", dpi)
        self._finish()
        return fig
