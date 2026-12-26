"""分类比较与组成。"""

import matplotlib.pyplot as plt

from ...core.base import PlotBase, drawing


class CompositionComparison(PlotBase):
    """绘图入口 plot_donut、plot_funnel。数据格式与同名示例一致。"""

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
