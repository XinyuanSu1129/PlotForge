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
