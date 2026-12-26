"""连续观测、区间、不确定性与组合版式。"""

import matplotlib.pyplot as plt
import pandas as pd

from ...core.base import PlotBase, drawing


class TrendSeries(PlotBase):
    """绘图入口 plot_step、plot_stem、plot_rolling。数据格式与同名示例一致。"""

    @drawing
    def plot_step(
        self,
        x,
        y,
        *,
        where="post",
        baseline=None,
        alpha=0.2,
        linewidth=2,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """阶梯图。where 指定跳变位于采样点之前、之后或中点。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param where: 阶梯跳转方向或区间带的布尔掩码
        :param baseline: 基线位置或堆叠算法，精确率图中控制基准线
        :param alpha: 不透明度，0 全透明，1 不透明
        :param linewidth: 图形主体的线宽，单位 pt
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
        ax.step(x, y, where=where, color=color, lw=linewidth)
        if baseline is not None:
            ax.fill_between(x, y, baseline, step=where, alpha=alpha, color=color)
        self._save(save_path, "plot_step.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_stem(
        self,
        x,
        y,
        *,
        bottom=0,
        orientation="vertical",
        size=6,
        linewidth=1.5,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """离散脉冲图。支持水平排列与非零基线。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param bottom: 脉冲图的起始基线
        :param orientation: vertical 为纵向，horizontal 为横向
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param linewidth: 图形主体的线宽，单位 pt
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
        dots, stems, base = ax.stem(x, y, bottom=bottom, orientation=orientation)
        dots.set(color=color, markersize=size)
        stems.set(color=color, linewidth=linewidth)
        base.set(color="#555555", linewidth=1)
        self._save(save_path, "plot_stem.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_rolling(
        self,
        x,
        y,
        *,
        window=7,
        center=True,
        min_periods=None,
        spread=1,
        raw_alpha=0.38,
        band_alpha=0.18,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """滚动平均与标准差带。window 按观测个数计。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param window: 滚动窗口中的观测数
        :param center: 滚动窗口居中或圆环中心文本
        :param min_periods: 计算窗口所需最少观测数
        :param spread: 带宽相对于滚动标准差的倍数
        :param raw_alpha: 原始曲线不透明度
        :param band_alpha: 区间带不透明度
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
        r = pd.Series(y).rolling(window, center=center, min_periods=min_periods)
        mean = r.mean().to_numpy()
        width = spread * r.std().to_numpy()
        ax.plot(x, y, color=color, alpha=raw_alpha, lw=1)
        ax.fill_between(x, mean - width, mean + width, color=color, alpha=band_alpha)
        ax.plot(x, mean, color=color, lw=2)
        self._save(save_path, "plot_rolling.png", dpi)
        self._finish()
        return fig
