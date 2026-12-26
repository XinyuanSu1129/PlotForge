"""样本分布、统计诊断与区间比较。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class UncertaintyInference(PlotBase):
    """绘图入口 plot_forest。数据格式与同名示例一致。"""

    @drawing
    def plot_forest(
        self,
        labels,
        estimate,
        lower,
        upper,
        *,
        reference=0,
        marker="s",
        capsize=4,
        size=6,
        linewidth=1.5,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """森林图。左右界为置信区间端点；比值类可将参考线设为 1。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param estimate: 逐组的点估计
        :param lower: 区间下端点，使用原始量纲
        :param upper: 区间上端点，使用原始量纲
        :param reference: 参考线的数值位置
        :param marker: 数据点的标记形状
        :param capsize: 误差棒端帽长度，单位 pt
        :param size: 散点面积或尺寸变量，折线标记用 pt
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
        e = np.asarray(estimate)
        ax.errorbar(
            e, labels, xerr=[e - lower, upper - e], fmt=marker, color=color, capsize=capsize, ms=size, lw=linewidth
        )
        ax.axvline(reference, ls="--", color="#8d4941")
        ax.invert_yaxis()
        ax.margins(y=0.14)
        self._save(save_path, "plot_forest.png", dpi)
        self._finish()
        return fig
