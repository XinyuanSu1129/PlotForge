# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
from typing import Optional, Union

import pandas as pd
import seaborn as sns
from matplotlib import pyplot as plt

from ...core.base import PlotBase, drawing


class DistributionCategories(PlotBase):
    """绘图入口 plot_box、plot_violin。数据格式与同名示例一致。"""

    @drawing
    def plot_box(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        show_grid: bool = True,
        colors: Optional[list] = None,
        **kwargs,
    ) -> None:
        """
        此方法用于绘制箱线图
        This method is used to plot a box plot.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: (str) 图片的保存路径
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) X 轴的标题
        :param y_label: (str) Y 轴的标题
        :param show_grid: (bool) 是否绘制网格，默认为 True
        :param colors: (list) 绘制的颜色
        :param kwargs: boxplot 方法中的关键字参数

        :return: None

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        # 查看是否给出绘图颜色
        color_palette = self.color_palette if colors is None else colors

        if x_label is None:
            x_label = self.x_label if self.x_label is not None else "X"

        if y_label is None:
            y_label = self.y_label if self.y_label is not None else "Y"

        # 关键字参数初始化
        image_title = kwargs.pop("title", None)
        width_height = kwargs.pop("width_height", (6, 4.5))

        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        for title, data_df in data_dic.items():
            # 检查并删除 Category_Index 列
            if self.Category_Index in data_df.columns:
                data_df = data_df.drop(columns=self.Category_Index)

            # 绘制箱线图
            plt.figure(figsize=width_height, dpi=200)

            # 执行 boxplot 函数
            bp = data_df.boxplot(patch_artist=True, return_type="dict", **kwargs)

            plt.grid(show_grid)  # 绘制网格

            # 设置箱线图颜色和线条粗细
            for patch, color in zip(bp["boxes"], color_palette):
                patch.set_facecolor(color)
                patch.set_edgecolor("black")
                patch.set_linewidth(2)

            for median in bp["medians"]:
                median.set_color("black")
                median.set_linewidth(2)

            for whisker in bp["whiskers"]:
                whisker.set_linewidth(2)

            for cap in bp["caps"]:
                cap.set_linewidth(2)

            # 设置标题
            if isinstance(image_title, str):
                plt.title(image_title, fontdict=self.font_title)
            elif image_title is True:
                plt.title(title, fontdict=self.font_title)

            # 坐标轴标题字体
            plt.xlabel(x_label, fontdict=self.font_title)
            plt.ylabel(y_label, fontdict=self.font_title)

            # 刻度轴字体
            plt.xticks(
                fontsize=self.font_ticket["size"],
                fontweight=self.font_ticket["weight"],
                fontfamily=self.font_ticket["family"],
                rotation=x_rotation,
            )
            plt.yticks(
                fontsize=self.font_ticket["size"],
                fontweight=self.font_ticket["weight"],
                fontfamily=self.font_ticket["family"],
                rotation=y_rotation,
            )

            plt.tight_layout()

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图像

        return None

    @drawing
    def plot_violin(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        show_grid: bool = True,
        colors: Optional[list] = None,
        show_line: bool = False,
        width: float = 0.6,
        **kwargs,
    ) -> None:
        """
        此方法用于绘制一个组小提琴图
        This method is used to plot a vollin plot.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: (str) 图片的保存路径
        :param dpi: 保存图片的精度，默认为 600
        :param x_label: X 轴的标题
        :param y_label: Y 轴的标题
        :param show_grid: 是否绘制网格，默认为 True
        :param colors: 绘制的颜色
        :param show_line: (bool) 显示连接线
        :param width: (float) 小提琴部分的宽度，默认为 0.6
        :param kwargs: 小提琴方法中的关键字参数

        :return: None

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        # 查看是否给出绘图颜色
        color_palette = self.color_palette if colors is None else colors

        if x_label is None:
            x_label = self.x_label if self.x_label is not None else "X"

        if y_label is None:
            y_label = self.y_label if self.y_label is not None else "Y"

        # 关键字参数初始化
        image_title = kwargs.pop("title", None)
        width_height = kwargs.pop("width_height", (6, 4.5))

        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        for title, data_df in data_dic.items():
            # 检查并删除 Category_Index 列
            if self.Category_Index in data_df.columns:
                data_df = data_df.drop(columns=self.Category_Index)

            melted_data = pd.melt(data_df)

            # 创建画布
            fig, ax = plt.subplots(figsize=width_height, dpi=200, facecolor="w")

            if isinstance(color_palette, (list, tuple)):
                color_palette = [color_palette[i % len(color_palette)] for i in range(len(data_df.columns))]
            # 小提琴图 (显示分布)
            sns.violinplot(
                x="variable",
                y="value",
                data=melted_data,
                hue="variable",
                palette=color_palette,
                width=width,
                linewidth=0.5,
                saturation=1,
                legend=False,
                ax=ax,
                **kwargs,
            )

            # 透明箱线图 (仅显示框线，隐藏箱体)
            sns.boxplot(
                x="variable",
                y="value",
                data=melted_data,
                width=0.2,
                showcaps=False,
                boxprops={"facecolor": "none"},
                whiskerprops={"linewidth": 0},
                medianprops={"color": "black"},
                ax=ax,
            )

            # 散点图 (显示数据点)
            sns.stripplot(x="variable", y="value", data=melted_data, size=4, color="black", alpha=0.6, ax=ax)

            # 折线图 (替代 pointplot=show_line)
            if show_line:  # 只有 show_line=True 时才绘制折线
                sns.pointplot(
                    x="variable",
                    y="value",
                    data=melted_data,
                    color="black",
                    linestyles="-",
                    markers="o",
                    markersize=5,
                    linewidth=1,
                    ax=ax,
                )

            plt.grid(show_grid)  # 绘制网格

            ax.set_xlim(-1, len(data_df.columns))  # 扩大一列以显示所有的数据 (第三方库的 BUG 导致)

            ax.set_xlabel(x_label)  # X 轴标题
            ax.set_ylabel(y_label)  # Y 轴标题

            # 设置标题
            if isinstance(image_title, str):
                plt.title(image_title, fontdict=self.font_title)
            elif image_title is True:
                plt.title(title, fontdict=self.font_title)

            # X 轴标题字体
            plt.xlabel(x_label, fontdict=self.font_title)
            # Y 轴标题字体
            plt.ylabel(y_label, fontdict=self.font_title)

            # 刻度轴字体
            plt.xticks(
                fontsize=self.font_ticket["size"],
                fontweight=self.font_ticket["weight"],
                fontfamily=self.font_ticket["family"],
                rotation=x_rotation,
            )
            plt.yticks(
                fontsize=self.font_ticket["size"],
                fontweight=self.font_ticket["weight"],
                fontfamily=self.font_ticket["family"],
                rotation=y_rotation,
            )

            plt.tight_layout()  # 调整布局

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图像

        return None
