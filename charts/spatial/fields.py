"""空间场、极坐标、三维曲面。二维网格采用行对应 y、列对应 x 的约定。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class SpatialFields(PlotBase):
    """绘图入口 plot_contour、plot_quiver、plot_stream。数据格式与同名示例一致。"""

    @drawing
    def plot_contour(
        self,
        x,
        y,
        z,
        *,
        levels=14,
        cmap="viridis",
        filled=True,
        labels=False,
        linewidth=0.6,
        bar_label="",
        alpha=0.9,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """等值线。输入一维坐标轴或与 z 同形的坐标矩阵。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param z: 高度值，网格行对应 y、列对应 x
        :param levels: 等值线层数或阈值序列
        :param cmap: 连续数值的颜色映射名称
        :param filled: 是否填充等值区域
        :param labels: 是否在等值线上显示高度
        :param linewidth: 图形主体的线宽，单位 pt
        :param bar_label: 色条的量名与单位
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
        if filled:
            mesh = ax.contourf(x, y, z, levels=levels, cmap=cmap, alpha=alpha)
        if not filled or labels:
            lines = ax.contour(
                x,
                y,
                z,
                levels=levels,
                linewidths=linewidth,
                **({"colors": "#242424"} if filled else {"cmap": cmap}),
            )
            if labels:
                ax.clabel(lines, fontsize=9)
        fig.colorbar(mesh if filled else lines, ax=ax, label=bar_label)
        ax._no_grid = True
        self._save(save_path, "plot_contour.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_quiver(
        self,
        x,
        y,
        u,
        v,
        *,
        stride=1,
        scale=None,
        pivot="middle",
        width=0.005,
        cmap="viridis",
        bar_label="Speed",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """向量场。方向取数据坐标，颜色编码向量模长。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param u: 水平向量分量，形状与网格一致
        :param v: 垂直向量分量，形状与网格一致
        :param stride: 相邻绘制位置跨越的网格数
        :param scale: 箭头缩放分母，越大越短
        :param pivot: 箭头对齐位置
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param cmap: 连续数值的颜色映射名称
        :param bar_label: 色条的量名与单位
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        X, Y = np.meshgrid(x, y) if np.ndim(x) == 1 else (x, y)
        X, Y, U, V = [np.asarray(a)[::stride, ::stride] for a in (X, Y, u, v)]
        q = ax.quiver(X, Y, U, V, np.hypot(U, V), angles="xy", scale=scale, pivot=pivot, width=width, cmap=cmap)
        fig.colorbar(q, ax=ax, label=bar_label)
        self._save(save_path, "plot_quiver.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_stream(
        self,
        x,
        y,
        u,
        v,
        *,
        density=1.1,
        cmap="viridis",
        linewidth=1.2,
        arrowsize=1.2,
        direction="both",
        bar_label="Speed",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """流线图。要求坐标递增且等间距。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param u: 水平向量分量，形状与网格一致
        :param v: 垂直向量分量，形状与网格一致
        :param density: 概率密度开关，流线图中为布线密度
        :param cmap: 连续数值的颜色映射名称
        :param linewidth: 图形主体的线宽，单位 pt
        :param arrowsize: 流向箭头相对大小
        :param direction: 积分方向，默认向前和向后
        :param bar_label: 色条的量名与单位
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        stream = ax.streamplot(
            x,
            y,
            u,
            v,
            color=np.hypot(u, v),
            density=density,
            cmap=cmap,
            linewidth=linewidth,
            arrowsize=arrowsize,
            integration_direction=direction,
        )
        fig.colorbar(stream.lines, ax=ax, label=bar_label)
        self._save(save_path, "plot_stream.png", dpi)
        self._finish()
        return fig
