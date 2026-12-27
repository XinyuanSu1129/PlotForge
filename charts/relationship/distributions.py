# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
from typing import Optional, Union

import seaborn as sns
from matplotlib import pyplot as plt
from matplotlib.ticker import FormatStrFormatter
from mpl_toolkits.axes_grid1 import make_axes_locatable

from ...core.base import PlotBase, drawing
from ...styles.config import restore_backend_frame


class RelationshipDistributions(PlotBase):
    """绘图入口 plot_2d_histogram、plot_jointdistribution。数据格式与同名示例一致。"""

    @drawing
    def plot_2d_histogram(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        bar_label: Optional[str] = None,
        bins: Union[int, list, tuple] = 20,
        colors: all = None,
        limit_value: float = 0.5,
        **kwargs,
    ) -> None:
        """
        绘制二维直方图，并尽量确保左侧主图是正方形的。右侧的颜色条与主图之间保留一定的距离
        Draw a two-dimensional histogram and try to make sure that the left main graph is square.
        Leave some distance between the color bar on the right and the main image.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: 保存路径，若无赋值则用初始化中的 self.save_path
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) 横坐标的标题，若无赋值则会显示 self.x_label，若仍无赋值则显示 'X'
        :param y_label: (str) 纵坐标的标题，若无赋值则会显示 self.y_label，若仍无赋值则显示 'Y'
        :param bar_label: (str) 色条的标题，若无赋值则显示 'Number of points per pixel'
        :param bins: (int / list / tuple) 每行 (X) 和每列 (Y) 中小方格的数量，此值越大则精度越高，但需要的数据也大；
                    也可以接收 list 或 tuple，此时第一项为 X 轴有被分成的小方格数量，第二项为 Y 轴被分成的小方格数量，默认为 20
        :param colors: (str) 颜色色系的名称，建议用渐变色调色板
        :param limit_value: (float) 数值低于此值时会显示白色，默认为 0.5 表示无值时
        :param kwargs: 绘制 2D 直方图时的关键字参数

        --- **kwargs ---

        - width_height: (tuple) 图片的宽度和高度，默认为 (6.5, 5)

        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值

        - custom_xticks: (list) 自定义 X 轴刻度
        - custom_yticks: (list) 自定义 Y 轴刻度
        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        # 获取调色板，建议用渐变色调色板
        if colors is not None:
            if isinstance(colors, str):
                color_palette = sns.color_palette(colors)
            else:
                color_palette = colors
        else:
            color_palette = "plasma"

        if x_label is None:
            x_label = self.x_label if self.x_label is not None else "X"

        if y_label is None:
            y_label = self.y_label if self.y_label is not None else "Y"

        if bar_label is None:
            bar_label = "Number of points per pixel"

        # 关键字参数初始化
        width_height = kwargs.pop("width_height", (6.5, 5))  # 只有 2D 直方图为 (6.5, 5)

        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)

        custom_xticks = kwargs.pop("custom_xticks", None)
        custom_yticks = kwargs.pop("custom_yticks", None)
        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        for title, data_df in data_dic.items():
            # 提取 X 和 Y 值
            x = data_df.iloc[:, 0]
            y = data_df.iloc[:, 1]

            # 创建直方图的图形和轴，调整大小以适应正方形主图和颜色条
            fig = plt.figure(figsize=width_height, dpi=200)

            # 创建具有正方形外观的主轴
            ax = fig.add_subplot(111)

            # 创建二维直方图
            hist2d_params = {"bins": bins, "cmap": color_palette}
            if limit_value is not None:
                hist2d_params["cmin"] = limit_value

            # 绘制二维直方图
            counts, xedges, yedges, image = ax.hist2d(x, y, **hist2d_params, **kwargs)

            # 设置刻度限制
            plt.xlim((x_min, x_max))
            plt.ylim((y_min, y_max))

            # 添加带刻度的边框
            ax.spines["top"].set_visible(True)
            ax.spines["right"].set_visible(True)
            ax.spines["bottom"].set_visible(True)
            ax.spines["left"].set_visible(True)

            # 创建与主图对齐并带有间隙的颜色条
            divider = make_axes_locatable(ax)
            cax = divider.append_axes(position="right", size="5%", pad=0.2)
            colorbar = plt.colorbar(image, cax=cax)
            colorbar.set_label(bar_label)
            colorbar.ax.tick_params(direction="in", length=3, width=1.5)

            # 设置颜色条刻度标签的格式为一位小数
            colorbar.formatter = FormatStrFormatter("%d")
            colorbar.update_ticks()

            # 设置颜色条两侧的刻度标记
            colorbar.ax.yaxis.set_ticks_position("both")

            # 为主图添加次要刻度
            ax.minorticks_on()
            ax.tick_params(which="minor", size=5, direction="in", colors="black")

            # 延长主刻度以提高可见性
            ax.tick_params(which="major", length=10, width=2)

            # 设置 X 和 Y 轴的标签
            ax.set_xlabel(x_label, fontdict=self.font_title)
            ax.set_ylabel(y_label, fontdict=self.font_title)

            # 在所有边启用刻度，但仅在左轴和下轴显示标签
            ax.tick_params(labeltop=False, labelright=False, top=True, right=True)
            ax.tick_params(which="major", direction="in", length=6, width=2)
            ax.tick_params(which="minor", direction="in", length=3, width=1)

            # X 轴刻度
            if custom_xticks is not None:
                ax.set_xticks(custom_xticks)

            # Y 轴刻度
            if custom_yticks is not None:
                ax.set_yticks(custom_yticks)

            # 设置 X 轴刻度标签的字体、大小和粗细，并旋转
            for ticks, rotation in [(ax.get_xticklabels(), x_rotation), (ax.get_yticklabels(), y_rotation)]:
                plt.setp(ticks, **self.font_ticket, rotation=rotation or 0)

            # 设置 bar 标题及字体、大小并加粗
            plt.ylabel(bar_label, fontdict=self.font_title)

            # 刻度轴字体
            plt.xticks(
                fontsize=self.font_ticket["size"],
                fontweight=self.font_ticket["weight"],
                fontfamily=self.font_ticket["family"],
            )
            plt.yticks(
                fontsize=self.font_ticket["size"],
                fontweight=self.font_ticket["weight"],
                fontfamily=self.font_ticket["family"],
            )

            plt.tight_layout()  # 调整布局

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图形

        return None

    @drawing
    def plot_jointdistribution(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        x_input: int = 0,
        y_input: int = 1,
        category: Optional[str] = None,
        kind: str = "scatter",
        colors: Union[list, tuple, None] = None,
        show_legend: bool = True,
        **kwargs,
    ) -> None:
        """
        绘制联合分布的散点图
        Plot a scatter plot of the joint distribution.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: 保存路径，若无赋值则用初始化中的 self.save_path
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) 横坐标的标题，若无赋值则会显示 self.x_label，若仍无赋值则显示 'X'
        :param y_label: (str) 纵坐标的标题，若无赋值则会显示 self.y_label，若仍无赋值则显示 'Y'
        :param x_input: (int) 使用的 X 轴数据在第几列，默认为第一列，0
        :param y_input: (int) 使用的 Y 轴数据在第几列，默认为第二列，1
        :param category: (str) 数据分类所用的列的名称，默认为 self.Category_Index
        :param kind: (str) 联合分布的数据类型，默认为 'scatter'，还有 'reg', 'resid', 'kde', 'hex'
        :param colors: (list / tuple) 用于绘制的颜色，默认为 sns 配色，此项长度必须与数据各类一致
        :param show_legend: (bool) 是否显示图例，默认为 True
        :param kwargs: 绘制条形图时的关键字参数

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值

        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        if x_label is None:
            x_label = "X"

        if y_label is None:
            y_label = "Y"

        # 数据的颜色
        if colors is None:
            colors = [
                "#1f77b4",  # 蓝色
                "#ff7f0e",  # 橙色
                "#2ca02c",  # 绿色
                "#d62728",  # 红色
                "#9467bd",  # 紫色
                "#8c564b",  # 棕色
                "#e377c2",  # 粉红色
                "#7f7f7f",  # 灰色
                "#bcbd22",  # 黄绿色
                "#17becf",  # 青色
            ]

        # 分类的列
        if category is None:
            category = self.Category_Index

        # 关键字参数初始化
        image_title = kwargs.pop("title", None)
        width_height = kwargs.pop("width_height", (6, 4.5))

        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)

        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        for title, data_df in data_dic.items():
            # 取出 X 和 Y 的数据
            first_column = data_df.columns[x_input]
            second_column = data_df.columns[y_input]

            # 获取前部分颜色，否则颜色与数量各类不同引发错误，sns.jointplot() 的问题
            num_unique_categories = data_df[category].nunique()
            colors = colors[:num_unique_categories]

            # 创建联合分布图，该函数返回一个 JointGrid 对象
            g = sns.jointplot(
                data=data_df,
                x=first_column,
                y=second_column,
                hue=category,
                kind=kind,
                palette=colors,
                xlim=(x_min, x_max) if x_min is not None or x_max is not None else None,
                ylim=(y_min, y_max) if y_min is not None or y_max is not None else None,
                legend=show_legend,
                space=0,
                **kwargs,
            )

            # Seaborn 默认去边框，恢复主图与边际图的科研坐标框。
            for axis in (g.ax_joint, g.ax_marg_x, g.ax_marg_y):
                restore_backend_frame(axis, self.style.frame)

            # 调整图形大小
            g.fig.set_size_inches(width_height)
            g.fig.set_dpi(200)

            # 设置标题
            if isinstance(image_title, str):
                plt.title(image_title, fontdict=self.font_title)
            elif image_title is True:
                plt.title(title, fontdict=self.font_title)

            g.ax_joint.set_xlabel(x_label, fontdict=self.font_title)
            g.ax_joint.set_ylabel(y_label, fontdict=self.font_title)

            # 设置 X 轴和 Y 轴的刻度线向内
            g.ax_joint.tick_params(axis="x", direction="in")
            g.ax_joint.tick_params(axis="y", direction="in")

            # 设置 X 轴刻度标签的字体、大小和加粗
            for label in g.ax_joint.get_xticklabels():
                label.set_family(self.font_ticket["family"])  # 设置刻度的字体类型
                label.set_fontsize(self.font_ticket["size"])  # 设置刻度的字体大小
                label.set_weight(self.font_ticket["weight"])  # 设置刻度的字体加粗
                label.set_rotation(x_rotation)  # 设置色条刻度的旋转

            # 设置 Y 轴刻度标签的字体、大小和加粗
            for label in g.ax_joint.get_yticklabels():
                label.set_family(self.font_ticket["family"])  # 设置刻度的字体类型
                label.set_fontsize(self.font_ticket["size"])  # 设置刻度的字体大小
                label.set_weight(self.font_ticket["weight"])  # 设置刻度的字体加粗
                label.set_rotation(y_rotation)  # 设置色条刻度的旋转

            # 设置图例标题和标签的字体、大小和加粗
            if show_legend:
                # 获取图例对象
                leg = g.ax_joint.get_legend()
                # 设置图例标题的样式
                leg.set_title(None)

                # 设置每个图例标签的样式
                for text in leg.get_texts():
                    text.set_fontfamily(self.font_legend["family"])  # 设置字体类型
                    text.set_fontsize(self.font_legend["size"])  # 设置字体大小
                    text.set_fontweight(self.font_legend["weight"])  # 设置字体加粗

            plt.tight_layout()  # 调整布局

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图像

        return None
