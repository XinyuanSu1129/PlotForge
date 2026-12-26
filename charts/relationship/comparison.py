"""分类比较与组成。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class RelationshipComparison(PlotBase):
    """绘图入口 plot_bubble。数据格式与同名示例一致。"""

    @drawing
    def plot_bubble(
        self,
        x,
        y,
        size,
        *,
        hue=None,
        cmap="coolwarm",
        max_area=400,
        alpha=0.78,
        edgecolor="white",
        bar_label="",
        labels=None,
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """气泡散点图。面积与输入大小成正比，颜色可表示第四变量。

        参数说明，默认值见签名。
        :param x: 横坐标或网格列坐标，按采样顺序传入
        :param y: 纵坐标或网格行坐标，与横坐标对应
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param hue: 颜色编码的连续变量，与观测一一对应
        :param cmap: 连续数值的颜色映射名称
        :param max_area: 最大气泡面积，单位 pt²
        :param alpha: 不透明度，0 全透明，1 不透明
        :param edgecolor: 图元边界颜色
        :param bar_label: 色条的量名与单位
        :param labels: 与数据按位置对应的类别名称
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        size = np.asarray(size, float)
        if size.min() < 0 or size.max() == 0:
            raise ValueError("气泡面积需要非负且至少有一个正值")
        dots = ax.scatter(
            x,
            y,
            s=size / size.max() * max_area,
            c=hue,
            cmap=cmap if hue is not None else None,
            alpha=alpha,
            edgecolors=edgecolor,
        )
        if hue is not None:
            fig.colorbar(dots, ax=ax, label=bar_label)
        if labels is not None:
            for a, b, label in zip(x, y, labels):
                ax.annotate(str(label), (a, b), xytext=(9, 4), textcoords="offset points")
        ax.margins(0.15)
        self._save(save_path, "plot_bubble.png", dpi)
        self._finish()
        return fig
