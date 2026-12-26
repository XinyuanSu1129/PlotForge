"""使用真实标签与预测结果绘图，无需传入模型。"""

import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay

from ...core.base import PlotBase, drawing


class MatrixMetrics(PlotBase):
    """绘图入口 plot_confusion。数据格式与同名示例一致。"""

    @drawing
    def plot_confusion(
        self,
        y_true,
        y_pred,
        dataset_name="Dataset",
        *,
        labels=None,
        normalize=None,
        cmap="Blues",
        save_path=True,
        dpi=600,
        **kwargs,
    ):
        """绘制混淆矩阵。normalize 可选 true、pred、all 或 None。"""
        _, ax = plt.subplots(figsize=(8, 6), layout="constrained")
        result = ConfusionMatrixDisplay.from_predictions(
            y_true, y_pred, labels=labels, normalize=normalize, cmap=cmap, ax=ax, **kwargs
        )
        ax.set_title(f"{dataset_name} Confusion Matrix")
        self._save(save_path, f"{dataset_name}_confusion.png", dpi)
        self._finish()
        return result.confusion_matrix
