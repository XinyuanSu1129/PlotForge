"""连续观测、区间、不确定性与组合版式。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class CompositionSeries(PlotBase):
    """绘图入口 plot_stackarea。数据格式与同名示例一致。"""

    @drawing
    def plot_stackarea(
        self,
        x,
        values,
        *,
        labels=None,
        baseline="zero",
        normalize=False,
        alpha=0.83,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """堆叠面积图。每行一个系列，可按列归一化。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param labels: 与数据按位置对应的类别名称
        :param baseline: 基线位置或堆叠算法，精确率图中控制基准线
        :param normalize: 是否转为占比；混淆矩阵可选 true、pred、all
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
        a = np.asarray(values, float)
        if normalize:
            if np.any(a < 0) or np.any(a.sum(axis=0) == 0):
                raise ValueError("占比要求非负且每列合计大于零")
            a = a / a.sum(axis=0)
        ax.stackplot(x, a, labels=() if labels is None else labels, baseline=baseline, alpha=alpha, colors=self.color_palette)
        if labels is not None and len(labels):
            ax.legend()
        self._save(save_path, "plot_stackarea.png", dpi)
        self._finish()
        return fig
