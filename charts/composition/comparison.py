"""分类比较与组成。"""

import matplotlib.pyplot as plt
import numpy as np

from ...core.base import PlotBase, drawing
from ...data.validation import sankey_stages


class CompositionComparison(PlotBase):
    """绘图入口 plot_donut、plot_funnel、plot_sankey。数据格式与同名示例一致。"""

    @drawing
    def plot_donut(
        self,
        labels,
        values,
        *,
        width=0.4,
        startangle=90,
        center="",
        autopct="%1.0f%%",
        pctdistance=0.8,
        labeldistance=1.08,
        width_height=(7, 6),
        save_path=True,
        dpi=600,
    ):
        """圆环图。中心可标总量，扇区标占比。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param width: 图元宽度，圆环用半径比例，柱图用分类间距单位
        :param startangle: 第一个扇区起始角度，单位度
        :param center: 滚动窗口居中或圆环中心文本
        :param autopct: 扇区占比格式
        :param pctdistance: 比例文字到圆心的半径倍数
        :param labeldistance: 类别文字到圆心的半径倍数
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        ax.pie(
            values,
            labels=labels,
            startangle=startangle,
            autopct=autopct,
            pctdistance=pctdistance,
            labeldistance=labeldistance,
            wedgeprops=dict(width=width, edgecolor="white"),
            textprops=dict(fontsize=self.style.font.note),
        )
        ax.text(0, 0, center, ha="center", va="center", fontsize=self.style.font.label)
        ax._no_grid = True
        self._save(save_path, "plot_donut.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_funnel(
        self,
        labels,
        values,
        *,
        height=0.86,
        percent=True,
        fmt="{:.0f}",
        width_height=(9, 4.8),
        save_path=True,
        dpi=600,
    ):
        """漏斗图。各阶段占比以首阶段为基准。

        参数说明，默认值见签名。
        :param labels: 与数据按位置对应的类别名称
        :param values: 观测值或数值矩阵，分组图中每行一个系列
        :param height: 条形高度，使用类别间距单位
        :param percent: 显示首阶段占比或数量
        :param fmt: 数值显示模板，柱标签使用百分号格式
        :param width_height: 画布宽和高，单位英寸
        :param save_path: 保存目录或布尔开关，True 使用实例设置
        :param dpi: 保存分辨率，单位为每英寸像素数
        :return: Matplotlib Figure，可继续调整或导出。
        """
        # 创建独立画布。Layout is resolved at draw time.
        fig = plt.figure(figsize=width_height, layout="constrained")
        ax = fig.add_subplot(projection="rectilinear")
        ax.set(xlabel=self.x_label or "", ylabel=self.y_label or "")
        if min(values) < 0 or values[0] <= 0:
            raise ValueError("首阶段应为正数，其他阶段不能为负")
        for i, v in enumerate(values):
            ax.barh(i, v, left=-v / 2, height=height, color=self.color_palette[i % len(self.color_palette)])
            ax.text(
                0,
                i,
                f"{v / values[0]:.1%}" if percent else fmt.format(v),
                ha="center",
                va="center",
                color="white",
                weight="bold",
            )
        ax.set_yticks(range(len(labels)), labels)
        ax.invert_yaxis()
        ax.set_xticks([])
        ax._no_grid = True
        self._save(save_path, "plot_funnel.png", dpi)
        self._finish()
        return fig

    @drawing
    def plot_sankey(
        self, source, target, values, *, via=None, gap=0.035, node_width=0.025,
        alpha=0.48, show_values=True, width_height=(9, 5), save_path=True, dpi=600,
    ):
        """桑基图。按首次出现排列节点，带宽与流量成正比，颜色跟随来源。

        :param source: 每条流的起点类别
        :param target: 每条流的终点类别
        :param values: 与流对应的正权重，相同路径相加
        :param via: 可选的中间阶段，单列 (N,) 或按阶段排列的多列 (S,N)
        :param gap: 节点间距相对于总流量高度的比例
        :param node_width: 节点宽度相对于流带跨度的比例
        :param show_values: 在节点旁显示总量
        """
        fig, ax = plt.subplots(figsize=width_height, layout="constrained")
        sankey_on(ax, source, target, values, via=via, style=self.style, palette=self.color_palette,
                  gap=gap, node_width=node_width, alpha=alpha, show_values=show_values)
        self._save(save_path, "plot_sankey.png", dpi)
        self._finish()
        return fig


def _sankey_nodes(ax, stages, weights, style, palette, gap, node_width, show_values):
    """各列共用流量比例，较少节点的列垂直居中。"""
    totals = []
    for stage in stages:
        nodes = dict.fromkeys(stage, 0.0)
        for name, weight in zip(stage, weights):
            nodes[name] += weight
        totals.append(nodes)

    total = weights.sum()
    count = max(map(len, totals))
    height = 1 + gap * (count - 1)
    starts = []
    last = len(stages) - 1
    for col, nodes in enumerate(totals):
        x = col * (1 + node_width)
        y = gap * (count - len(nodes)) / 2
        starts.append({})
        for i, (name, weight) in enumerate(nodes.items()):
            starts[col][name] = y
            h = weight / total
            color = palette[i % len(palette)] if col == 0 else style.font.color
            if col == last:
                ax.bar(x - node_width, h, bottom=y, width=node_width, align="edge", color=color)
            else:
                ax.bar(x, h, bottom=y, width=-node_width, align="edge", color=color)
            label = f"{name}   {weight:g}" if show_values else str(name)
            # 中间列的标签落在流带上，用画布底色隔开文字与流带。
            box = dict(fc=ax.get_facecolor(), ec="none", pad=2) if 0 < col < last else None
            ax.text(x + .025 if col == last else x - node_width - .025, y + h / 2,
                    label, ha="left" if col == last else "right", va="center",
                    fontsize=style.font.tick, color=style.font.color, bbox=box)
            y += h + gap
    ax.set(xlim=(-node_width, last * (1 + node_width)), ylim=(height + .02, -.02))
    ax.set_axis_off()
    return starts


def sankey_on(ax, source, target, values, *, style, via=None, palette=None, gap=.035,
              node_width=.025, alpha=.48, show_values=True):
    """在已有坐标轴中绘制已校验的流量数据，各段颜色均跟随初始来源。"""
    stages = sankey_stages(source, target, via)
    weights = np.asarray(values, float)
    total = weights.sum()
    palette = style.canvas.palette if palette is None else palette
    starts = _sankey_nodes(ax, stages, weights, style, palette, gap, node_width, show_values)
    ranks = [{name: i for i, name in enumerate(nodes)} for nodes in starts]
    x = np.linspace(0, 1, 200)
    blend = x * x * (3 - 2 * x)
    for col, (left, right) in enumerate(zip(stages, stages[1:])):
        # 每段独立分配流入和流出位置，同一来源在中间节点两侧占据相同区间。
        outgoing, incoming = starts[col].copy(), starts[col + 1].copy()
        flows = {}
        for origin, a, b, weight in zip(source, left, right, weights):
            key = (ranks[0][origin], a, b)
            flows[key] = flows.get(key, 0.0) + weight

        def order(flow):
            origin, a, b = flow
            return origin, ranks[col][a], ranks[col + 1][b]

        for i, a, b in sorted(flows, key=order):
            h = flows[i, a, b] / total
            y = outgoing[a] * (1 - blend) + incoming[b] * blend
            ax.fill_between(x + col * (1 + node_width), y, y + h,
                            color=palette[i % len(palette)], alpha=alpha, linewidth=0)
            outgoing[a] += h
            incoming[b] += h
