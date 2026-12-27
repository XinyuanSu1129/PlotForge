"""对称网络与环形连线。节点顺序与输入矩阵一致。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch, Wedge
from matplotlib.path import Path

from ...core.base import PlotBase, drawing
from ...data.edge_styles import edge_overrides


class NetworkCharts(PlotBase):
    @drawing
    def plot_network(
        self, values, *, labels=None, groups=None, positions=None, circular=False,
        threshold=0, point_area=480, line_width=3, line_color="#268782",
        negative_color="#db694e", alpha=.6, edge_styles=None, width_height=(7, 6), save_path=True, dpi=600,
    ):
        """无向网络。按绝对权重筛边，正负分色，线宽随权重线性变化。

        :param values: 对称权重矩阵，零表示无边，忽略对角线
        :param labels: 节点标签
        :param groups: 节点类别
        :param positions: 可选二维节点坐标
        :param circular: 按输入顺序绘制等角度环形色带及弧线
        :param threshold: 显示边的绝对权重下限
        :param point_area: 节点面积，pt²
        :param line_width: 最大线宽，pt
        :param line_color: 正边颜色
        :param negative_color: 负边颜色
        :param alpha: 边不透明度
        :param edge_styles: 可选逐边样式列表，source/target 为零基序号或唯一字符串标签；line_style、line_color、line_width、alpha 覆盖显示，不改变权重
        """
        overrides = edge_overrides(values, labels, edge_styles)
        a = np.asarray(values, float)
        n = len(a)
        names = list(labels if labels is not None else getattr(values, "columns", range(1, n + 1)))
        cats = list(groups) if groups is not None else [0] * n
        hues = {k: self.color_palette[i % len(self.color_palette)] for i, k in enumerate(dict.fromkeys(cats))}
        angles = np.pi / 2 - np.arange(n) * 2 * np.pi / n
        xy = np.column_stack([np.cos(angles), np.sin(angles)]) if positions is None else np.asarray(positions, float)
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        peak = np.abs(np.triu(a, 1)).max()
        for i, j in zip(*np.triu_indices(n, 1)):
            w = a[i, j]
            if w == 0 or abs(w) < threshold:
                continue
            color = line_color if w > 0 else negative_color
            width = line_width * abs(w) / peak
            opts = dict(color=color, linewidth=width, alpha=alpha)
            opts.update(overrides.get((i,j), {}))
            if circular:
                path = Path([xy[i], xy[i] * .26, xy[j] * .26, xy[j]],
                            [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4])
                ax.add_patch(PathPatch(path, facecolor="none", edgecolor=opts.pop("color"), **opts))
            else:
                ax.plot(*xy[[i, j]].T, **opts)
        for i, (point, name, category) in enumerate(zip(xy, names, cats)):
            color = hues[category]
            if circular:
                theta, span = np.degrees(angles[i]), 174 / n
                ax.add_patch(Wedge((0, 0), 1.1, theta - span, theta + span, width=.10, fc=color, zorder=3))
                point = point * 1.24
                ink = self.style.font.color
            else:
                ax.scatter(*point, s=point_area, color=color, edgecolors="white", linewidths=1.2, zorder=3)
                ink = "white"
            ax.text(*point, str(name), color=ink, ha="center", va="center", fontsize=self.style.font.note, zorder=4)
        ax.margins(.17)
        ax.set_aspect("equal")
        ax.set_axis_off()
        self._save(save_path, "plot_network.png", dpi)
        self._finish()
        return fig
