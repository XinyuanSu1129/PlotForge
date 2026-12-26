"""分类比较与组成。"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ...core.base import PlotBase, drawing


class MatrixComparison(PlotBase):
    """绘图入口 plot_bubble_matrix、plot_contingency。数据格式与同名示例一致。"""

    @drawing
    def plot_bubble_matrix(
        self,
        values,
        *,
        rows=None,
        columns=None,
        max_area=390,
        cmap="coolwarm",
        annotate=True,
        fmt="{:g}",
        bar_label="",
        vmin=None,
        vmax=None,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """气泡矩阵。面积编码绝对值，色标编码带符号的数值。

        参数说明，默认值见签名。
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param rows: 行标签或曲面行采样上限
        :param columns: 子图列数或矩阵列标签，曲面图中为列采样上限
        :param max_area: 最大气泡面积，单位 pt²
        :param cmap: 连续数值的颜色映射名称
        :param annotate: 是否显示每个单元的数值
        :param fmt: 数值显示模板，柱标签使用百分号格式
        :param bar_label: 色条的量名与单位
        :param vmin: 色标低端数值
        :param vmax: 色标高端数值
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        df = pd.DataFrame(values, index=rows, columns=columns)
        y, x = np.indices(df.shape)
        a = df.to_numpy(dtype=float)
        dots = ax.scatter(
            x,
            y,
            c=a,
            s=np.abs(a) / (np.nanmax(abs(a)) or 1) * max_area,
            cmap=cmap,
            vmin=vmin,
            vmax=vmax,
            alpha=0.8,
        )
        ax.set_xticks(range(df.shape[1]), df.columns)
        ax.set_yticks(range(df.shape[0]), df.index)
        ax.set(xlim=(-0.5, df.shape[1] - 0.35), ylim=(df.shape[0] - 0.5, -0.5))
        fig.colorbar(dots, ax=ax, label=bar_label)
        if annotate:
            for i, j in np.ndindex(a.shape):
                if np.isfinite(a[i, j]):
                    ax.annotate(
                        fmt.format(a[i, j]),
                        (j, i),
                        xytext=(12, 0),
                        textcoords="offset points",
                        va="center",
                        fontsize=self.style.font.note,
                    )
        self._save(save_path, "plot_bubble_matrix.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_contingency(
        self,
        first,
        second,
        *,
        normalize=False,
        cmap="YlGnBu",
        annotate=True,
        margins=False,
        width_height=(8, 5),
        save_path=True,
        dpi=600,
    ):
        """两个分类变量的列联表。每行一对类别，可按行、列或全表计算比例。

        参数说明，默认值见签名。
        :param first: 同一行观测的分类标签
        :param second: 同一行观测的分类标签
        :param normalize: index 按行，columns 按列，all 全表，False 为频数
        :param cmap: 连续数值的颜色映射名称
        :param annotate: 是否显示每个单元的数值
        :param margins: 是否附加行列合计
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        import seaborn as sns

        if len(first) != len(second):
            raise ValueError("两个类别向量须逐行对应")
        # Align by position, not pandas index. 避免原索引错位造成意外丢行。
        table = pd.crosstab(np.asarray(first), np.asarray(second), normalize=normalize, margins=margins)
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        sns.heatmap(table, annot=annotate, cmap=cmap, fmt=".1%" if normalize else "d", ax=ax)
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        self._save(save_path, "plot_contingency.png", dpi)
        self._finish()
        return fig
