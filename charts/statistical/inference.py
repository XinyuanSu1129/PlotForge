"""样本分布、统计诊断与区间比较。"""

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_curve

from ...core.base import PlotBase, drawing


class StatisticalInference(PlotBase):
    """绘图入口 plot_bland_altman、plot_residuals、plot_precision_recall。数据格式与同名示例一致。"""

    @drawing
    def plot_bland_altman(
        self,
        first,
        second,
        *,
        factor=1.96,
        size=34,
        alpha=0.78,
        limit_color="#a44e40",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """一致性分析。横轴为两次测量均值，纵轴为前者减后者。

        参数说明，默认值见签名。
        :param first: 第一种测量结果
        :param second: 第二种测量结果，须与第一组逐项配对
        :param factor: 一致性界限的标准差倍数
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param alpha: 不透明度，0 全透明，1 不透明
        :param limit_color: 一致性界限颜色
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
        a, b = np.asarray(first), np.asarray(second)
        if a.shape != b.shape or a.size < 2:
            raise ValueError("至少两对等长的测量值")
        delta = a - b
        bias = delta.mean()
        half = factor * delta.std(ddof=1)
        ax.scatter((a + b) / 2, delta, color=color, s=size, alpha=alpha)
        for v in (bias - half, bias, bias + half):
            ax.axhline(v, color=color if v == bias else limit_color, ls="-" if v == bias else "--")
            ax.annotate(
                f"{v:.2f}",
                (1, v),
                xycoords=("axes fraction", "data"),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
            )
        self._save(save_path, "plot_bland_altman.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_residuals(
        self,
        observed,
        predicted,
        *,
        standardize=False,
        alpha=0.75,
        size=32,
        reference=0,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """残差图。残差定义为实测减预测，可按样本标准差缩放。

        参数说明，默认值见签名。
        :param observed: 实测值
        :param predicted: 预测值
        :param standardize: 是否除以残差样本标准差
        :param alpha: 不透明度，0 全透明，1 不透明
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param reference: 参考线的数值位置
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
        r = np.asarray(observed) - np.asarray(predicted)
        if standardize:
            if not r.std(ddof=1) > 0:
                raise ValueError("残差标准差必须大于零")
            r = r / r.std(ddof=1)
        ax.scatter(predicted, r, s=size, alpha=alpha, color=color)
        ax.axhline(reference, color="#a44e40", ls="--")
        self._save(save_path, "plot_residuals.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_precision_recall(
        self,
        truth,
        scores,
        *,
        positive=1,
        baseline=True,
        linewidth=2,
        alpha=0.12,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """二分类精确率与召回率。图例给出平均精确率 AP。

        参数说明，默认值见签名。
        :param truth: 每个观测的真实标签
        :param scores: 每个观测属于正类的得分
        :param positive: 正类对应的标签
        :param baseline: 基线位置或堆叠算法，精确率图中控制基准线
        :param linewidth: 图形主体的线宽，单位 pt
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
        p, r, _ = precision_recall_curve(truth, scores, pos_label=positive)
        ap = average_precision_score(truth, scores, pos_label=positive)
        ax.step(r, p, where="post", color=color, lw=linewidth, label=f"AP = {ap:.3f}")
        ax.fill_between(r, 0, p, step="post", color=color, alpha=alpha)
        if baseline:
            ax.axhline(np.mean(np.asarray(truth) == positive), ls="--", color="#a44e40")
        ax.set(xlabel="Recall", ylabel="Precision", ylim=(0, 1.05))
        ax.legend()
        self._save(save_path, "plot_precision_recall.png", dpi)
        self._finish()
        return fig
