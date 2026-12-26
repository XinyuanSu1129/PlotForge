"""样本分布、统计诊断与区间比较。"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from ...core.base import PlotBase, drawing


class MatrixInference(PlotBase):
    """绘图入口 plot_correlation。数据格式与同名示例一致。"""

    @drawing
    def plot_correlation(
        self,
        data,
        *,
        method="pearson",
        triangle="lower",
        annotate=True,
        fmt=".2f",
        cmap="RdBu_r",
        square=True,
        min_periods=2,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """数值列相关矩阵。按变量对排除缺失值，颜色固定在 −1 到 1。

        参数说明，默认值见签名。
        :param data: 每列一个变量的数值表
        :param method: 相关系数或聚类的计算方法
        :param triangle: 显示上三角、下三角或完整矩阵
        :param annotate: 是否显示每个单元的数值
        :param fmt: 数值显示模板，柱标签使用百分号格式
        :param cmap: 连续数值的颜色映射名称
        :param square: 单元格是否为正方形
        :param min_periods: 计算窗口所需最少观测数
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        corr = pd.DataFrame(data).corr(method=method, numeric_only=True, min_periods=min_periods)
        mask = {
            "lower": np.triu(np.ones(corr.shape, bool), 1),
            "upper": np.tril(np.ones(corr.shape, bool), -1),
            "full": None,
        }[triangle]
        sns.heatmap(corr, mask=mask, annot=annotate, fmt=fmt, cmap=cmap, square=square, vmin=-1, vmax=1, ax=ax)
        self._save(save_path, "plot_correlation.png", dpi)
        self._finish()
        return fig
