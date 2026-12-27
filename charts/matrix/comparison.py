"""分类比较与组成。"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ...core.base import PlotBase, drawing
from ...styles.config import restore_backend_frame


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
        restore_backend_frame(ax, self.style.frame)
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        self._save(save_path, "plot_contingency.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_upset(
        self, values, *, columns=None, sort=False, show_values=True, point_area=78,
        line_width=2, bar_width=.65, neutral_color="#d9e3e7",
        width_height=(9, 5.4), save_path=True, dpi=600,
    ):
        """UpSet 交集图。每行一个对象，按完整成员组合计数，全零行独立成列。

        :param values: 对象乘集合的 0/1 或布尔矩阵
        :param columns: 集合名称，默认采用表头或编号
        :param sort: 按交集大小降序排列，默认保留首次出现顺序
        :param show_values: 显示各组合的对象数
        :param neutral_color: 未加入集合的圆点颜色
        """
        from collections import Counter

        data = np.asarray(values, bool)
        if columns is None:
            columns = getattr(values, "columns", range(1, data.shape[1] + 1))
        counts = Counter(map(tuple, data))
        groups = counts.most_common() if sort else list(counts.items())
        x = np.arange(len(groups))
        fig, (top, dots) = plt.subplots(2, sharex=True, figsize=width_height,
                                        height_ratios=(3, 2), layout="constrained")
        colors = self.color_palette
        shades = [colors[max(0, sum(row) - 1) % len(colors)] for row, _ in groups]
        bars = top.bar(x, [n for _, n in groups], width=bar_width, color=shades)
        if show_values:
            top.bar_label(bars, padding=4, fontsize=self.style.font.note)
        top.set(xlabel=self.style.x.label or "", ylabel=self.y_label or "Count", ylim=(0, max(counts.values()) * 1.18))
        for i in range(data.shape[1]):
            if i % 2 == 0:
                dots.axhspan(i - .5, i + .5, color=neutral_color, alpha=.24, lw=0)
            dots.scatter(x, np.full(len(x), i), s=point_area, color=neutral_color, linewidths=0)
        for j, (row, _) in enumerate(groups):
            y = np.flatnonzero(row)
            dots.plot([j] * len(y), y, color=shades[j], linewidth=line_width)
            dots.scatter([j] * len(y), y, color=shades[j], s=point_area, linewidths=0, zorder=3)
        dots.set_yticks(range(data.shape[1]), [f"{c}   {n}" for c, n in zip(columns, data.sum(axis=0))])
        dots.set(ylim=(data.shape[1] - .5, -.5), xlim=(-.6, len(x) - .4), xticks=[], xlabel=self.x_label or "")
        dots._no_grid = True
        self._save(save_path, "plot_upset.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_polar_heatmap(
        self, values, *, rows=None, columns=None, colormap="viridis", colorbar_label="",
        colorbar_min=None, colorbar_max=None, gap=48, line_width=.8,
        width_height=(8, 6.5), save_path=True, dpi=600,
    ):
        """极坐标热图。行从内向外排列，列顺时针排列。

        :param values: 数值矩阵
        :param rows: 各圈名称
        :param columns: 扇区名称
        :param gap: 留给行名的开口角度，度
        :param colormap: 色带名称
        :param colorbar_min: 色标下限
        :param colorbar_max: 色标上限
        :param colorbar_label: 颜色条标题
        :param line_width: 单元格分隔线宽，pt
        """
        a = np.asarray(values, float)
        m, n = a.shape
        if rows is None:
            rows = values.index if isinstance(values, pd.DataFrame) else range(1, m + 1)
        columns = list(columns if columns is not None else getattr(values, "columns", range(1, n + 1)))
        fig, ax = plt.subplots(figsize=width_height, layout="constrained", subplot_kw=dict(projection="polar"))
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        start = np.deg2rad(gap / 2)
        angles = np.linspace(start, 2 * np.pi - start, n + 1)
        radii = np.arange(m + 1) + max(2, m * .65)
        from matplotlib.colors import Normalize

        norm = Normalize(colorbar_min, colorbar_max)
        norm.autoscale_None(a)
        mesh = plt.cm.ScalarMappable(norm=norm, cmap=colormap)
        for radius, row in zip(radii, a):
            ax.bar(angles[:-1], np.ones(n), bottom=radius, width=np.diff(angles), align="edge",
                   color=mesh.to_rgba(row), edgecolor="white", linewidth=line_width)
        ax.set_xticks((angles[1:] + angles[:-1]) / 2, columns)
        ax.set_yticks([])
        ax.set_ylim(0, radii[-1])
        ax.spines["polar"].set_visible(False)
        ax.grid(False)
        ax._no_grid = True
        for row, radius in zip(rows, radii[:-1] + .5):
            ax.text(0, radius, str(row), ha="center", va="center", fontsize=self.style.font.note,
                    color=self.style.font.color)
        fig.colorbar(mesh, ax=ax, shrink=.68, label=colorbar_label, pad=.1)
        self._save(save_path, "plot_polar_heatmap.png", dpi)
        self._finish()
        return fig
