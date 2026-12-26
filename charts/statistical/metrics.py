"""使用真实标签与预测结果绘图，无需传入模型。"""

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import roc_auc_score, roc_curve

from ...core.base import PlotBase, drawing


class StatisticalMetrics(PlotBase):
    """绘图入口 plot_roc_curve。数据格式与同名示例一致。"""

    @drawing
    def plot_roc_curve(
        self, y_true, y_score, dataset_name="Dataset", *, classes=None, color_list=None, save_path=True, dpi=600
    ):
        """一维分数对应最后一类。二维分数按 classes 列顺序绘制各类 ROC，返回 AUC 字典。"""
        y = np.asarray(y_true)
        scores = np.asarray(y_score)
        labels = list(np.unique(y) if classes is None else classes)
        if len(labels) < 2 or len(labels) != len(set(labels)) or set(labels) != set(y):
            raise ValueError("classes 应与真实标签一致且至少有两类")
        if scores.ndim == 1 and len(labels) == 2:
            labels, scores = labels[1:], scores[:, None]
        if scores.shape != (len(y), len(labels)):
            raise ValueError("分数应为二分类正类分数或样本数 × 类别数矩阵")
        _, ax = plt.subplots(figsize=(8, 6), layout="constrained")
        auc = {}
        colors = self.color_palette if color_list is None else color_list
        for i, label in enumerate(labels):
            binary = y == label
            fpr, tpr, _ = roc_curve(binary, scores[:, i])
            auc[label] = roc_auc_score(binary, scores[:, i])
            ax.plot(fpr, tpr, color=colors[i % len(colors)], label=f"{label} (AUC = {auc[label]:.3f})")
        ax.set(xlabel="False Positive Rate", ylabel="True Positive Rate")
        ax.legend(loc="lower right")
        ax.plot([0, 1], [0, 1], "k--")
        ax.set_title(f"ROC Curve ({dataset_name})")
        self._save(save_path, f"{dataset_name}_roc.png", dpi)
        self._finish()
        return auc

    @drawing
    def plot_volcano(
        self, effect, p_values, *, labels=None, effect_threshold=1, p_threshold=.05,
        point_area=22, alpha=.72, line_width=1, line_style="--", line_color="#83929d",
        neutral_color="#bfcbd0", width_height=(8, 5), save_path=True, dpi=600,
    ):
        """火山图。传入已计算的效应量和概率，函数不执行检验或多重校正。

        :param effect: 有符号效应量，通常为 log2 倍数变化
        :param p_values: 原始或校正后的 P 值，须在轴标题注明
        :param labels: 每点一个标签，空字符串跳过
        :param effect_threshold: 效应绝对值下限
        :param p_threshold: P 值上限
        :param neutral_color: 未同时达到两项阈值的点色
        """
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        x = np.asarray(effect, float)
        p = np.asarray(p_values, float)
        y = -np.log10(p)
        hit = (p <= p_threshold) & (np.abs(x) >= effect_threshold)
        guide = dict(color=line_color, linewidth=line_width, linestyle=line_style, zorder=1)
        for pos in (-effect_threshold, effect_threshold):
            ax.axvline(pos, **guide)
        ax.axhline(-np.log10(p_threshold), **guide)
        colors = self.color_palette
        for mask, color, name in (
            (~hit, neutral_color, "未达阈值"),
            (hit & (x < 0), colors[0], "负向"),
            (hit & (x > 0), colors[1 % len(colors)], "正向"),
        ):
            ax.scatter(x[mask], y[mask], s=point_area, alpha=alpha, color=color,
                       linewidths=0, label=f"{name}  {mask.sum()}", zorder=2)
        if labels is not None:
            for a, b, label in zip(x, y, labels):
                if label:
                    ax.annotate(str(label), (a, b), xytext=(0, 6), textcoords="offset points",
                                ha="center", fontsize=self.style.font.note, color=self.style.font.color)
        radius = max(abs(x).max(), effect_threshold) * 1.15
        ax.set(xlim=(-radius, radius), ylim=(0, max(1, y.max(), -np.log10(p_threshold)) * 1.32),
               xlabel=self.x_label or "Effect", ylabel=self.y_label or "−log10(P)")
        ax.legend(loc="upper center", ncol=3)
        self._save(save_path, "plot_volcano.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_manhattan(
        self, groups, positions, p_values, *, labels=None, p_threshold=.05, point_area=15,
        alpha=.72, line_color="#bd493e", line_width=1.2, line_style="--",
        width_height=(10, 4.8), save_path=True, dpi=600,
    ):
        """曼哈顿图。按首次出现顺序拼接各组的观测位置跨度。

        :param groups: 每个点的区段
        :param positions: 段内位置，非负
        :param p_values: 概率，范围 (0,1]
        :param labels: 每点标签，空字符串略过
        :param p_threshold: 参考线对应的概率，调用方决定校正方式
        :param point_area: 点面积，pt²
        :param alpha: 点不透明度
        :param line_color: 阈值线与显著点颜色
        :param line_width: 阈值线宽
        :param line_style: 阈值线型
        """
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        g, x, p = np.asarray(groups, dtype=object), np.asarray(positions, float), np.asarray(p_values, float)
        names = list(dict.fromkeys(g))
        y = -np.log10(p)
        gap = max(np.ptp(x) * .05, 1e-9)
        offset, ticks = 0, []
        names_array = None if labels is None else list(labels)
        for i, group in enumerate(names):
            idx = np.flatnonzero(g == group)
            loc = x[idx] - x[idx].min() + offset
            ticks.append((offset + loc.max()) / 2)
            offset = loc.max() + gap
            color = self.color_palette[i % len(self.color_palette)]
            colors = [line_color if p[k] <= p_threshold else color for k in idx]
            ax.scatter(loc, y[idx], c=colors, s=point_area, alpha=alpha, linewidths=0)
            if labels is not None:
                for pos, k in zip(loc, idx):
                    if names_array[k]:
                        ax.annotate(str(names_array[k]), (pos, y[k]), xytext=(0, 5), textcoords="offset points",
                                    ha="center", fontsize=self.style.font.note)
        ax.axhline(-np.log10(p_threshold), color=line_color, lw=line_width, ls=line_style)
        ax.set_xticks(ticks, names)
        ax.set(ylim=(0, 1.17 * max(1, y.max(), -np.log10(p_threshold))),
               ylabel=self.y_label or "−log10(P)", xlabel=self.x_label or "")
        self._save(save_path, "plot_manhattan.png", dpi)
        self._finish()
        return fig
