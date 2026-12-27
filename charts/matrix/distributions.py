# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
from typing import Optional, Union

import seaborn as sns
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator

from ...core.base import PlotBase, drawing
from ...styles.config import restore_backend_frame


class MatrixDistributions(PlotBase):
    """绘图入口 plot_heatmap。数据格式与同名示例一致。"""

    @drawing
    def plot_heatmap(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        display_digit: bool = True,
        colors: all = None,
        **kwargs,
    ) -> None:
        """
        此方法用于绘制热图图像
        This method is used to draw a heatmap.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: 保存路径，若无赋值则用初始化中的 self.save_path
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) 横坐标的标题，若无赋值则会显示 self.x_label，若仍无赋值则显示 'X'
        :param y_label: (str) 纵坐标的标题，若无赋值则会显示 self.y_label，若仍无赋值则显示 'Y'
        :param display_digit: (bool) 是否显示数字，若为 True 则在图中会显示数字，默认为 True
        :param colors: (str) 颜色色系的名称，默认为红蓝色系，建议用渐变色调色板
        :param kwargs: 绘制热图时的关键字参数

        :return: None

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - custom_xticks: (list) 自定义 X 轴刻度
        - custom_yticks: (list) 自定义 Y 轴刻度
        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度

        - cbar: (bool) 是否显示色条
        - cbar_interval: (float) 色条数值的显示间隔
        - vmin: (float) 色条的最小值
        - vmax: (float) 色条的最大值

        - text_mapping: (dict) 数字与其它文本的映射，比 display_digit 优先度更高，默认为无映射
        - txt_format: (str) 方框中的内容的显示格式，'data_dic' 表示整数，'.2f' 表示小数点后两位有效数字，默认为不改变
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
            color_palette = sns.color_palette("vlag")

        if x_label is None:
            x_label = self.x_label if self.x_label is not None else "X"

        if y_label is None:
            y_label = self.y_label if self.y_label is not None else "Y"

        # 关键字参数初始化
        image_title = kwargs.pop("title", None)
        width_height = kwargs.pop("width_height", (6, 4.5))

        custom_xticks = kwargs.pop("custom_xticks", True)
        custom_yticks = kwargs.pop("custom_yticks", True)
        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        show_cbar = kwargs.get("cbar", True)  # 是否显示色条，该项在绘制时需要用到，故用 get 属性
        cbar_interval = kwargs.pop("cbar_interval", None)
        cbar_min = kwargs.pop("cbar_min", None)
        cbar_max = kwargs.pop("cbar_max", None)

        text_mapping = kwargs.pop("text_mapping", None)
        txt_format = kwargs.pop("txt_format", "")

        for title, data_df in data_dic.items():
            # 检查并删除 Category_Index 列
            if self.Category_Index in data_df.columns:
                data_df = data_df.drop(columns=self.Category_Index)

            # 将数字数据转换为字母数据
            if text_mapping is not None:
                data_df = data_df.round().astype(int)  # 将数据四舍五入到整数
                letter_data_df = data_df.applymap(text_mapping.get)

            else:
                letter_data_df = None

            annot_value = letter_data_df if letter_data_df is not None else display_digit  # 使用动态选择的注释数据

            # 绘制热图
            plt.figure(figsize=width_height, dpi=200)
            ax = sns.heatmap(
                data_df,
                cmap=color_palette,
                annot=annot_value,
                annot_kws=self.font_legend,
                fmt=txt_format,
                xticklabels=custom_xticks,
                yticklabels=custom_yticks,
                vmin=cbar_min,
                vmax=cbar_max,
                **kwargs,
            )

            restore_backend_frame(ax, self.style.frame)

            # 更改色条显示
            if show_cbar:
                # 获取原始颜色条对象
                cbar = ax.collections[0].colorbar

                # 设置色条刻度的间隔
                if cbar_interval is not None:
                    locator = MultipleLocator(base=cbar_interval)
                    cbar.ax.yaxis.set_major_locator(locator)
                    plt.draw()  # 这里需要重新绘制，确保色条刻度更新

                # 使用映射创建自定义的色条标签
                if text_mapping is not None:
                    labels = [
                        text_mapping.get(int(float(item.get_text())), "") for item in cbar.ax.get_yticklabels()
                    ]
                    locations = cbar.ax.get_yticks()
                    cbar.ax.yaxis.set_major_locator(plt.FixedLocator(locations))  # 添加回 FixedLocator
                    cbar.ax.set_yticklabels(labels, minor=False)

                # 获取刻度标签对象并设置字体样式
                yticklabels = cbar.ax.get_yticklabels()
                for label in yticklabels:
                    label.set_size(self.font_ticket["size"])
                    label.set_weight(self.font_ticket["weight"])
                    label.set_family(self.font_ticket["family"])

            # 设置标题
            if isinstance(image_title, str):
                plt.title(image_title, fontdict=self.font_title)
            elif image_title is True:
                plt.title(title, fontdict=self.font_title)

            # 设置坐标轴标签和标题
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

            plt.tight_layout()  # 调整布局

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图形

        return None
