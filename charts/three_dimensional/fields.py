"""空间场、极坐标、三维曲面。二维网格采用行对应 y、列对应 x 的约定。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class ThreeDimensionalFields(PlotBase):
    """绘图入口 plot_surface、plot_wireframe、plot_scatter3d、plot_trajectory3d。数据格式与同名示例一致。"""

    @drawing
    def plot_surface(
        self,
        x,
        y,
        z,
        *,
        cmap="viridis",
        elevation=28,
        azimuth=-55,
        alpha=0.93,
        rows=60,
        columns=60,
        linewidth=0.15,
        bar_label="",
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """三维曲面。rows 和 columns 限制两个方向的渲染采样数。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param z: 高度值，网格行对应 y、列对应 x
        :param cmap: 连续数值的颜色映射名称
        :param elevation: 观察仰角，单位度
        :param azimuth: 水平方位角，单位度
        :param alpha: 不透明度，0 全透明，1 不透明
        :param rows: 行标签或曲面行采样上限
        :param columns: 子图列数或矩阵列标签，曲面图中为列采样上限
        :param linewidth: 图形主体的线宽，单位 pt
        :param bar_label: 色条的量名与单位
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="3d")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        X, Y = np.meshgrid(x, y) if np.ndim(x) == 1 else (x, y)
        surf = ax.plot_surface(
            X,
            Y,
            np.asarray(z),
            cmap=cmap,
            rcount=rows,
            ccount=columns,
            alpha=alpha,
            linewidth=linewidth,
            edgecolor="#ffffff60",
        )
        ax.view_init(elev=elevation, azim=azimuth)
        fig.colorbar(surf, ax=ax, shrink=0.65, pad=0.14, label=bar_label)
        self._save(save_path, "plot_surface.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_wireframe(
        self,
        x,
        y,
        z,
        *,
        stride=3,
        linewidth=0.8,
        elevation=28,
        azimuth=-55,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """三维网格。stride 指定相邻网线跨越的样本步数。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param z: 高度值，网格行对应 y、列对应 x
        :param stride: 相邻绘制位置跨越的网格数
        :param linewidth: 图形主体的线宽，单位 pt
        :param elevation: 观察仰角，单位度
        :param azimuth: 水平方位角，单位度
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="3d")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        color = self.color_palette[0]
        X, Y = np.meshgrid(x, y) if np.ndim(x) == 1 else (x, y)
        ax.plot_wireframe(X, Y, np.asarray(z), rstride=stride, cstride=stride, color=color, lw=linewidth)
        ax.view_init(elev=elevation, azim=azimuth)
        self._save(save_path, "plot_wireframe.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_scatter3d(
        self,
        x,
        y,
        z,
        *,
        hue=None,
        size=34,
        marker="o",
        cmap="plasma",
        alpha=0.8,
        elevation=24,
        azimuth=-50,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """三维散点图。可用颜色与面积额外编码两列数据。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param z: 高度值，网格行对应 y、列对应 x
        :param hue: 颜色编码的连续变量，与观测一一对应
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param marker: 数据点的标记形状
        :param cmap: 连续数值的颜色映射名称
        :param alpha: 不透明度，0 全透明，1 不透明
        :param elevation: 观察仰角，单位度
        :param azimuth: 水平方位角，单位度
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="3d")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        dots = ax.scatter(
            x, y, z, c=hue, s=size, marker=marker, cmap=cmap if hue is not None else None, alpha=alpha
        )
        ax.view_init(elev=elevation, azim=azimuth)
        if hue is not None:
            fig.colorbar(dots, ax=ax, shrink=0.65, pad=0.14)
        self._save(save_path, "plot_scatter3d.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_trajectory3d(
        self,
        x,
        y,
        z,
        *,
        linewidth=2,
        mark_ends=True,
        elevation=23,
        azimuth=-55,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """三维轨迹。保持原始行序，圆形与三角形分别标记首尾。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param z: 高度值，网格行对应 y、列对应 x
        :param linewidth: 图形主体的线宽，单位 pt
        :param mark_ends: 是否区分起点与终点
        :param elevation: 观察仰角，单位度
        :param azimuth: 水平方位角，单位度
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="3d")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        color = self.color_palette[0]
        ax.plot(x, y, z, color=color, lw=linewidth)
        if mark_ends:
            for i, symbol in [(0, "o"), (-1, "^")]:
                ax.scatter(x[i], y[i], z[i], s=60, marker=symbol)
        ax.view_init(elev=elevation, azim=azimuth)
        self._save(save_path, "plot_trajectory3d.png", dpi)
        self._finish()
        return fig
