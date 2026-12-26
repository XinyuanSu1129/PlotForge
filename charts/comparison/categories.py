# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import Optional, Union

import numpy as np
from matplotlib import pyplot as plt

from ...core.base import PlotBase, drawing


class ComparisonCategories(PlotBase):
    """绘图入口 plot_bars。数据格式与同名示例一致。"""

    @drawing
    def plot_bars(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        show_line: Union[bool, float] = False,
        show_label: bool = False,
        colors: all = None,
        bar_width: float = 0.15,
        **kwargs,
    ) -> None:
        """
        绘制带有平均线的条形图
        Plotting bar charts with average lines.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: 保存路径，若无赋值则用初始化中的 self.save_path
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) 横坐标的标题，若无赋值则会显示 self.x_label，若仍无赋值则显示 'X'
        :param y_label: (str) 纵坐标的标题，若无赋值则会显示 self.y_label，若仍无赋值则显示 'Y'
        :param show_line: (bool/float) 是否显示水平线，为 True 时显示均值，为 float 时为该值，默认为 False
        :param show_label: (bool) 是否显示图例，默认为 False
        :param colors: (str) 颜色色系的名称，建议用渐变色调色板
        :param bar_width: (float) 条的宽度，默认为 0.15
        :param kwargs: 绘制条形图时的关键字参数

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值

        - custom_xticks: (list) 自定义 X 轴刻度
        - custom_yticks: (list) 自定义 Y 轴刻度
        - custom_legend: (list) 自定义注释，只有 show_label == True 时才有意义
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

        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)

        custom_xticks = kwargs.pop("custom_xticks", None)
        custom_yticks = kwargs.pop("custom_yticks", None)
        custom_legend = kwargs.pop("custom_legend", None)
        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        for title, data_df in data_dic.items():
            # 检查并删除 Category_Index 列
            if self.Category_Index in data_df.columns:
                data_df = data_df.drop(columns=self.Category_Index)

            # 从 DataFrame 中提取数据
            data = data_df.values
            num_x_values = len(data_df.index.tolist())
            num_y_values = len(data_df.columns.tolist())
            x = np.arange(num_y_values)

            if show_line is True:
                mean_values = data.mean(axis=0)
            else:
                mean_values = None

            # 创建图形
            plt.figure(figsize=width_height, dpi=200)

            # custom_legend 被赋值的情况
            if custom_legend is not None:
                # 长度一致时
                if len(custom_legend) == num_x_values:
                    for i in range(num_x_values):
                        bars = plt.bar(
                            x + i * bar_width,
                            data[i, :],
                            width=bar_width,
                            label=custom_legend[i],
                            color=color_palette[i % len(color_palette)],
                        )

                        # 添加自定义线
                        if isinstance(show_line, float) or isinstance(show_line, int):
                            plt.axhline(
                                y=show_line,
                                color="red",
                                linestyle="--",
                                alpha=0.7,
                            )

                        # 添加均值线
                        elif show_line is True:
                            plt.axhline(
                                y=mean_values[i],
                                color=bars[i].get_facecolor(),
                                linestyle="--",
                                alpha=0.7,
                            )

                # 长度不一致时
                else:
                    class_name = self.__class__.__name__  # 获取类名
                    method_name = inspect.currentframe().f_code.co_name  # 获取方法名
                    raise ValueError(
                        f"\033[95mIn {method_name} of {class_name}\033[0m, "
                        f"the length of the colors list should match the number of categories. "
                        f"The DataFrame line number should be the same as the custom_legend length. "
                        f"The DataFrame has {num_x_values} lines, "
                        f"but the custom_legend is {len(custom_legend)}."
                    )

            # custom_legend 未被赋值的情况
            else:
                for i in range(num_x_values):
                    bars = plt.bar(
                        x + i * bar_width, data[i, :], width=bar_width, color=color_palette[i % len(color_palette)]
                    )

                    # 添加自定义线
                    if isinstance(show_line, float) or isinstance(show_line, int):
                        plt.axhline(
                            y=show_line,
                            color="red",
                            linestyle="--",
                            alpha=0.7,
                        )

                    # 添加均值线
                    elif show_line is True:
                        plt.axhline(
                            y=mean_values[i],
                            color=bars[i].get_facecolor(),
                            linestyle="--",
                            alpha=0.7,
                        )

            # 设置刻度限制
            plt.xlim((x_min, x_max))
            plt.ylim((y_min, y_max))

            # X 轴刻度
            if custom_xticks is not None:
                locations, _ = plt.xticks()  # 获取当前图表的 X 轴刻度位置
                valid_locations = locations[1:-1]  # 取用中间有效区间，只有 X 轴需要此操作
                plt.xticks(ticks=valid_locations, labels=custom_xticks)

            # Y 轴刻度
            locations, _ = plt.yticks()  # 获取当前图表的 Y 轴刻度位置
            if custom_yticks is not None:
                locations, _ = plt.yticks()  # 获取当前图表的 Y 轴刻度位置
                plt.yticks(ticks=locations, labels=custom_yticks)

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

            if show_label:
                plt.legend(prop=self.font_legend)

            plt.tight_layout()  # 调整布局

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图形

        return None
