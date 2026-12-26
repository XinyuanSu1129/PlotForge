"""空间场、极坐标、三维曲面。二维网格采用行对应 y、列对应 x 的约定。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class ComparisonFields(PlotBase):
    """绘图入口 plot_radar。数据格式与同名示例一致。"""

    @drawing
    def plot_radar(
        self,
        labels,
        series,
        *,
        maximum=1,
        alpha=0.16,
        linewidth=2,
        marker="o",
        clockwise=True,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """雷达图。各指标应已换算为同一量纲，每个系列首尾自动相接。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param series: 系列名或按名称组织的系列字典
        :param maximum: 雷达图半径上限
        :param alpha: 不透明度，0 全透明，1 不透明
        :param linewidth: 图形主体的线宽，单位 pt
        :param marker: 数据点的标记形状
        :param clockwise: 是否按顺时针排列
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="polar")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False)
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1 if clockwise else 1)
        ax.set_xticks(angles, labels)
        ax.set_ylim(0, maximum)
        for name, v in series.items():
            (line,) = ax.plot(np.r_[angles, angles[0]], np.r_[v, v[0]], marker=marker, lw=linewidth, label=name)
            ax.fill(angles, v, alpha=alpha, color=line.get_color())
        ax.legend(loc="upper left", bbox_to_anchor=(1.12, 1))
        self._save(save_path, "plot_radar.png", dpi)
        self._finish()
        return fig
