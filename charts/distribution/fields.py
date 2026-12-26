"""空间场、极坐标、三维曲面。二维网格采用行对应 y、列对应 x 的约定。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class DistributionFields(PlotBase):
    """绘图入口 plot_rose。数据格式与同名示例一致。"""

    @drawing
    def plot_rose(
        self,
        angles,
        *,
        bins=16,
        degrees=True,
        weights=None,
        area=True,
        offset="N",
        gap=0.08,
        alpha=0.84,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """方向玫瑰图。面积模式用频数平方根作半径，径向刻度仍显示频数。

        参数说明，默认值见签名。
        :param angles: 方向样本，可含负角度
        :param bins: 分箱数、边界或分箱算法
        :param degrees: True 使用度，False 使用弧度
        :param weights: 每个观测的相对权重
        :param area: 是否按面积而非半径表示频数
        :param offset: 极坐标零度的方向
        :param gap: 扇区间隔比例
        :param alpha: 不透明度，0 全透明，1 不透明
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="polar")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        color = self.color_palette[0]
        a = np.deg2rad(angles) if degrees else np.asarray(angles)
        n, edges = np.histogram(a % (2 * np.pi), bins=bins, range=(0, 2 * np.pi), weights=weights)
        ax.set_theta_zero_location(offset)
        ax.set_theta_direction(-1)
        ax.bar(
            edges[:-1],
            np.sqrt(n) if area else n,
            width=np.diff(edges) * (1 - gap),
            align="edge",
            alpha=alpha,
            color=color,
        )
        if area:
            ticks = np.linspace(0, n.max(), 5)[1:]
            ax.set_yticks(np.sqrt(ticks), [f"{t:g}" for t in ticks])
        self._save(save_path, "plot_rose.png", dpi)
        self._finish()
        return fig
