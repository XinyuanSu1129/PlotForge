"""两层嵌套圆。叶节点面积严格正比于输入。"""

import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

from ...core.base import PlotBase, drawing


def _ring(radii):
    """将各圆心放在同一圆周，相邻圆的间距按最大半径预留。"""
    n = len(radii)
    radius = max(radii)
    orbit = 0 if n == 1 else 1.045 * radius / np.sin(np.pi / n)
    angles = np.pi / 2 - np.arange(n) * 2 * np.pi / n
    return orbit * np.column_stack((np.cos(angles), np.sin(angles))), orbit + radius


class CircleCharts(PlotBase):
    @drawing
    def plot_nested_circles(
        self, groups, labels, values, *, show_values=True, alpha=.85, line_width=1.3,
        width_height=(9, 6), save_path=True, dpi=600,
    ):
        """嵌套圆形图。外圈仅表示分组，子圆面积表示数值。

        :param groups: 每项所属的父类别
        :param labels: 子项名称
        :param values: 每项正数值
        :param show_values: 标注子项数值
        :param alpha: 子圆不透明度
        :param line_width: 外框线宽，pt
        """
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        names, weights = list(labels), np.asarray(values, float)
        clusters = []
        for group in dict.fromkeys(groups):
            idx = np.flatnonzero(np.asarray(groups, dtype=object) == group)
            offsets, radius = _ring(np.sqrt(weights[idx]))
            clusters.append((group, idx, offsets, radius * 1.04))
        centers, _ = _ring([item[-1] for item in clusters])
        for k, (center, (group, idx, offsets, radius)) in enumerate(zip(centers, clusters)):
            color = self.color_palette[k % len(self.color_palette)]
            ax.add_patch(Circle(center, radius, facecolor="none", edgecolor=color, lw=line_width))
            for j, pos in zip(idx, center + offsets):
                ax.add_patch(Circle(pos, np.sqrt(weights[j]), color=color, alpha=alpha, lw=0))
                text = f"{names[j]}\n{weights[j]:g}" if show_values else str(names[j])
                ax.text(*pos, text, ha="center", va="center", color="white", fontsize=self.style.font.note)
            ax.text(*(center + [0, radius * 1.045]), group, ha="center", va="bottom", color=color,
                    fontsize=self.style.font.label, bbox=dict(facecolor="white", edgecolor="none", pad=1))
        ax.autoscale_view()
        ax.set_aspect("equal")
        ax.set_axis_off()
        self._save(save_path, "plot_nested_circles.png", dpi)
        self._finish()
        return fig
