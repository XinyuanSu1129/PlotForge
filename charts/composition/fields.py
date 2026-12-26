"""空间场、极坐标、三维曲面。二维网格采用行对应 y、列对应 x 的约定。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing


class CompositionFields(PlotBase):
    """绘图入口 plot_ternary。数据格式与同名示例一致。"""

    @drawing
    def plot_ternary(
        self,
        parts,
        *,
        labels=("A", "B", "C"),
        divisions=5,
        size=36,
        alpha=0.8,
        grid_color="#a6a69b",
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """三元组成图。每行三个非负组分，自动除以该行总和。

        参数说明，默认值见签名。
        :param parts: 每行三个非负组成量
        :param labels: 与数据按位置对应的类别名称
        :param divisions: 每条三角边的等分数
        :param size: 散点面积或尺寸变量，折线标记用 pt
        :param alpha: 不透明度，0 全透明，1 不透明
        :param grid_color: 三角坐标的辅助网线颜色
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
        v = np.asarray(parts, float)
        if v.ndim != 2 or v.shape[1] != 3 or np.any(v < 0) or np.any(v.sum(1) <= 0):
            raise ValueError("需要 N×3 非负数组，行和大于零")
        # Barycentric coordinates. 按左下、右下、顶部三个顶点作加权和。
        corners = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2]])
        xy = (v / v.sum(1, keepdims=True)) @ corners
        for i, (p, label) in enumerate(zip(corners, labels)):
            b, c = np.roll(corners, -i, axis=0)[1:]
            for t in np.arange(divisions) / divisions:
                seg = np.array([b, c]) * (1 - t) + t * p
                ax.plot(*seg.T, color=grid_color if t else "#343434", lw=0.65 if t else 1.3)
            ax.text(
                *(p + (p - corners.mean(0)) * 0.1), label, ha="center", va="center", fontsize=self.style.font.label
            )
        ax.scatter(*xy.T, s=size, color=color, alpha=alpha, zorder=4)
        ax.set(aspect="equal", xlim=(-0.14, 1.14), ylim=(-0.09, 1))
        ax.set_axis_off()
        self._save(save_path, "plot_ternary.png", dpi)
        self._finish()
        return fig
