import inspect
from itertools import cycle

# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
from typing import Optional, Union

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import is_color_like
from pandas import DataFrame
from sympy import symbols, sympify

from ...core.base import PlotBase, drawing


class TrendLine(PlotBase):
    """绘图入口 plot_line。数据格式与同名示例一致。"""

    @drawing
    def plot_line(
        self,
        data_dic: Optional[dict] = None,
        data_df: Optional[DataFrame] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        image_title: str = "",
        show: bool = True,
        show_in_one: Optional[bool] = None,
        width_height: Optional[tuple] = None,
        show_grid: Optional[bool] = None,
        alpha: Optional[float] = None,
        show_label: Optional[bool] = None,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        x_min: Union[int, float, None] = None,
        x_max: Union[int, float, None] = None,
        y_min: Union[int, float, None] = None,
        y_max: Union[int, float, None] = None,
        background_color: Optional[str] = None,
        background_transparency: Optional[float] = None,
        line_color: Union[str, list, tuple, None] = None,
        line_style: Optional[str] = None,
        line_width: Optional[float] = None,
        marker: str | None = None,
        marker_size: float = 6,
        marker_face: str = "white",
        marker_edge_width: float = 1.35,
        marker_every: int = 1,
        value_labels: bool = False,
        value_format: str = "{:g}",
        label_offset: tuple = (0, 7),
        label_every: int = 1,
        **kwargs,
    ) -> None:
        """
        绘制线形统计图
        :param marker: 数据点形状，例如 o 为空心圆的轮廓，None 不绘制
        :param marker_size: 标记直径，单位 pt
        :param marker_face: 标记填充色，none 为透明
        :param marker_edge_width: 标记描边宽度
        :param marker_every: 每隔多少个数据点绘制一次标记
        :param value_labels: 是否在观测点旁标出纵坐标
        :param value_format: 格式模板，如 {:.1f}
        :param label_offset: 文字相对数据点的水平和垂直偏移，单位 pt
        :param label_every: 标注间隔，按行计
        Draw a line chart.

        # 关键参数 (6)
        :param data_dic: (dict) 若被赋值，则会对该 dic 进行绘图
        :param data_df: (DataFrame) 若被赋值，则会对该 Dataframe 进行绘图
        :param save_path: (str) 保存目录，若无赋值则用初始化中的 self.save_path，若为 False 或 None 则为不保存
                          注意：应为保存的目录而非具体路径
        :param dpi: (int) 图片保存的精度，只有在需要保存时才有意义，默认为 dpi=600，无赋值侧沿用初始化中的 dpi
        :param image_title: (str) 图的标题，默认为无标题
        :param show: (bool) 是否显示图片，默认为 True

        # 绘制参数 (13)
        :param show_in_one: (bool) 是否将所有数据展示在一张图片里，默认为 False
        :param width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)
        :param show_grid: (bool) 是否显示网格，默认不显示
        :param alpha: (float) 线条的透明度，默认为 1，表示不透明
        :param show_label: (bool) 是否展示线条注解，默认为否
        :param x_label: (str) X 轴的标题，默认为原列中的标题，若有则为该标题
        :param y_label: (str) Y 轴的标题，默认为原列中的标题，若有则为该标题
        :param x_min: (int / float) 横坐标的最小值
        :param x_max: (int / float) 横坐标的最大值
        :param y_min: (int / float) 纵坐标的最小值
        :param y_max: (int / float) 纵坐标的最大值
        :param background_color: (str / tuple) 设置图片的背景颜色，默认为无
        :param background_transparency: (float) 背景色的透明程度，最小越透明，只有存在背景色时才有意义，默认为 0.15

        # 线条参数 (3)
        :param line_color: (list / tuple) 线条的颜色，即 line 图像线条的颜色
                          line_color 为长度大于 1 的 list / tuple 时，只有 show_in_one == True 时才有意义
        :param line_style: (str) 最上方线条的风格，即 line 图像线条的风格，默认为线状
        :param line_width: (float) 线条的粗细程度，默认为 3

        :return: None

        --- **kwargs ---

        # 坐标轴部分 (6)
        - custom_xticks: (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
        - custom_yticks: (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
        - x_rotation: (float) X 轴刻度旋转的角度
        - y_rotation: (float) Y 轴刻度旋转的角度
        - invert_x: (bool) 反转 X 轴，默认为 False
        - invert_y: (bool) 反转 Y 轴，默认为 False

        # 标记注释 (2)
        - target_index: (int / list) 标注点 list，或 int (为索引)
        - annotate_text: (str / list) 标注文字 list，或 str，只有在 target_index 存在的情况下才有意义，
                             且与target_index一一对应

        # 填充部分 (3)
        - fill_area: (bool) 是否填充，默认为 False
        - fill_color: (tuple, str) 填充颜色，默认为线条的颜色，如为 show_in_one 则只能为线条色，只有在 fill_area 为 True 时才有意义
        - fill_alpha: (float) 填充透明度，默认为 0.4，只有在 fill_area 为 True 时才有意义

        # 标记部分 (27)
        - x_marker_range: (tuple) 以 X 轴区域标记，可接受 list 和 tuple，当为 list 时表示闭区间，当为 tuple 时表示开区间
        - x_marker: (str) 以 X 轴区域标记时的标记符号，只有当 x_marker_range 被赋值时才有意义
        - x_marker_color: (str / tuple) 以 X 轴区域标记时的颜色，默认为红色，只有当 x_marker_range 被赋值时才有意义
        - x_marker_size: (int) 以 X 轴区域标记时的标记大小，只有当 x_marker_range 被赋值时才有意义
        - x_marker_interval: (int) 对于以 X 轴区域标记，每几个点标记一个，默认为 1 表示全标记，
                                 只有当 x_marker_range 被赋值时才有意义
        - y_marker_range: (tuple) Y 轴区域标记，可接受 list 和 tuple，当为 list 时表示闭区间，当为 tuple 时表示开区间
        - y_marker: (str) 以y轴区域标记时的标记符号，只有当 y_marker_range 被赋值时才有意义
        - y_marker_color: (str / tuple) 以 Y 轴区域标记时的颜色，默认为蓝色，只有当 y_marker_range 被赋值时才有意义
        - y_marker_size: (int) 以 Y 轴区域标记时的标记大小，只有当 y_marker_range 被赋值时才有意义
        - y_marker_interval: (int) 对于以 Y 轴区域标记，每几个点标记一个，默认为 1 表示全标记，
                                 只有当 y_marker_range 被赋值时才有意义
        - expression: (str) 表达式，用以表达式标记
        - expression_marker: (str) 表达式标记时的符号，只有当 expression 被赋值时才有意义
        - expression_marker_color: (str / tuple) 以表达式记时的颜色，默认为绿色，只有当 expression 被赋值时才有意义
        - expression_marker_size: (int) 以表达式标记时的标记大小，只有当 expression 被赋值时才有意义
        - expression_marker_interval: (int) 对于以表达式标记，每几个点标记一个，默认为 1 表示全标记，
                                          只有当 expression 被赋值时才有意义
        - max_show:  (bool) 是否显示最大值，默认为 False
        - max_show_marker: (str) 最大值的标记符号，只有 max_show 为 True 时才有意义
        - max_show_label: (str) 最大值的标签名，默认不显示，只有 max_show 为 True 时才有意义
        - max_show_color: (str / tuple) 最大值符号的颜色，默认为红色，只有 max_show 为 True 时才有意义
        - max_show_size:  (int) 最大值符号的大小，默认为 20，只有 max_show 为 True 时才有意义
        - max_show_text: (bool) 最大值标出，默认不显示，只有 max_show 为 True 时才有意义

        - min_show:  (bool) 是否显示最小值，默认为 False
        - min_show_marker: (str) 最小值的标记符号，只有 min_show 为 True 时才有意义
        - min_show_label: (str) 最小值的标签名，默认不显示，只有 min_show 为 True 时才有意义
        - min_show_color: (str / tuple) 最小值符号的颜色，默认为绿色，只有 min_show 为 True 时才有意义
        - min_show_size: (int) 最小值符号的大小，默认为 20，只有 min_show为True时才有意义
        - min_show_text: (bool) 最小值标出，默认不显示，只有 max_show 为 True 时才有意义
        """

        # data_dic 与 data_df 被赋值的情况
        if data_dic is not None and data_df is not None:  # 两个均被赋值时
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"data_dic and data_df should not be assigned at the same time."
            )
        elif data_dic is not None:  # 只有 data_dic 被赋值时
            data_dic = self._frames(data_dic)
        elif data_df is not None:  # 只有 data_df 被赋值时
            data_dic = {"Untitled": data_df}
        else:
            data_dic = self._frames(None)

        line_save_path = self._directory(save_path)

        if show_in_one is None:
            show_in_one = self.show_in_one if self.show_in_one is not None else False

        if width_height is None:
            width_height = self.width_height if self.width_height is not None else (6, 4.5)

        if show_grid is None:
            show_grid = self.grid if self.grid is not None else True

        if alpha is None:
            alpha = self.alpha if self.alpha is not None else 1

        if show_label is None:
            show_label = self.show_label if self.show_label is not None else False

        if x_label is None:
            x_label = self.x_label if self.x_label is not None else "X"

        if y_label is None:
            y_label = self.y_label if self.y_label is not None else "Y"

        if x_min is None:
            x_min = self.x_min

        if x_max is None:
            x_max = self.x_max

        if y_min is None:
            y_min = self.y_min

        if y_max is None:
            y_max = self.y_max

        if background_color is None:
            background_color = self.background_color

        if background_transparency is None:
            background_transparency = (
                self.background_transparency if self.background_transparency is not None else 0.15
            )

        if line_color is None:
            line_color = self.line_color if self.line_color is not None else self.color_palette
        if is_color_like(line_color):
            line_color = [line_color]
        line_color_single = line_color[0]

        if line_style is None:
            line_style = self.line_style if self.line_style is not None else "-"

        if line_width is None:
            line_width = self.line_width if self.line_width is not None else 3

        # 检查关键字参数

        # 检查关键字参数的 list
        custom_xticks = kwargs.get("custom_xticks", None)
        custom_yticks = kwargs.get("custom_yticks", None)
        x_rotation = kwargs.get("x_rotation", None)
        y_rotation = kwargs.get("y_rotation", None)
        invert_x = kwargs.get("invert_x", False)
        invert_y = kwargs.get("invert_y", False)

        # 标记注释 (2)
        target_index = kwargs.get("target_index", None)
        annotate_text = kwargs.get("annotate_text", None)

        # 填充部分 (3)
        fill_area = kwargs.get("fill_area", False)
        fill_color = kwargs.get("fill_color", line_color_single)
        fill_alpha = kwargs.get("fill_alpha", 0.4)

        # 根据 X 范围寻找 (5)
        x_marker_range = kwargs.get("x_marker_range", None)
        x_marker = kwargs.get("x_marker", "^")
        x_marker_color = kwargs.get("x_marker_color", "red")
        x_marker_size = kwargs.get("x_marker_size", 20)
        x_marker_interval = kwargs.get("x_marker_interval", 1)

        # 根据 Y 范围寻找 (5)
        y_marker_range = kwargs.get("y_marker_range", None)
        y_marker = kwargs.get("y_marker", "v")
        y_marker_color = kwargs.get("y_marker_color", "blue")
        y_marker_size = kwargs.get("y_marker_size", 20)
        y_marker_interval = kwargs.get("y_marker_interval", 1)

        # 根据表达式寻找 (5)
        expression = kwargs.get("expression", None)
        expression_marker = kwargs.get("expression_marker", "o")
        expression_marker_color = kwargs.get("expression_marker_color", "green")
        expression_marker_size = kwargs.get("expression_marker_size", 20)
        expression_marker_interval = kwargs.get("expression_marker_interval", 1)

        # 寻找最大值 (6)
        max_show = kwargs.get("max_show", False)
        max_show_marker = kwargs.get("max_show_marker", "^")
        max_show_label = kwargs.get("max_show_label", None)
        max_show_color = kwargs.get("max_show_color", "red")
        max_show_size = kwargs.get("max_show_size", 20)
        max_show_text = kwargs.get("max_show_text", False)

        # 寻找最小值 (6)
        min_show = kwargs.get("min_show", False)
        min_show_marker = kwargs.get("min_show_marker", "v")
        min_show_label = kwargs.get("min_show_label", None)
        min_show_color = kwargs.get("min_show_color", "green")
        min_show_size = kwargs.get("min_show_size", 20)
        min_show_text = kwargs.get("min_show_text", False)

        # 将所有图片展示在同一张图中
        if show_in_one:
            # 创建新的图形窗口
            plt.figure(figsize=width_height, dpi=200)

            # 展示在同一张图中时使用迭代器
            line_color_iteration = cycle(line_color)

            # 初始化全局的最大和最小值
            x_min_global = float("inf")
            x_max_global = float("-inf")
            y_min_global = float("inf")
            y_max_global = float("-inf")

            # 遍历 dict ，更新最大和最小值
            for df in data_dic.values():
                x_min_global = min(x_min_global, df.iloc[:, 0].min())
                x_max_global = max(x_max_global, df.iloc[:, 0].max())
                y_min_global = min(y_min_global, df.iloc[:, 1].min())
                y_max_global = max(y_max_global, df.iloc[:, 1].max())

        else:
            # 不需要迭代器
            line_color_iteration = None
            x_min_global = None
            x_max_global = None
            y_min_global = None
            y_max_global = None

        # 遍历 dict 以获取数据
        for title, data_df in data_dic.items():
            xs = data_df.iloc[:, 0].to_numpy()
            ys = data_df.iloc[:, 1].to_numpy()

            # 不绘制在同一张图中
            if not show_in_one:
                # 创建新的图形窗口
                plt.figure(figsize=width_height, dpi=200)

                # 绘制线型统计图
                plt.plot(
                    data_df.iloc[:, 0],
                    data_df.iloc[:, 1],
                    color=line_color_single,
                    linestyle=line_style,
                    linewidth=line_width,
                    marker=marker,
                    markersize=marker_size,
                    markerfacecolor=marker_face,
                    markeredgewidth=marker_edge_width,
                    markevery=marker_every,
                    zorder=1,
                    alpha=alpha,
                    label=title,
                )

                # 填充折线图下方的区域
                if fill_area:
                    plt.fill_between(
                        x=data_df.iloc[:, 0], y1=data_df.iloc[:, 1], color=fill_color, alpha=fill_alpha
                    )

                plt.autoscale()

                plt.xlim((x_min, x_max))
                plt.ylim((y_min, y_max))
                if custom_xticks is not None:
                    plt.xticks(custom_xticks)
                if custom_yticks is not None:
                    plt.yticks(custom_yticks)

                x_lower_limit = x_min
                x_upper_limit = x_max
                y_lower_limit = y_min
                y_upper_limit = y_max

            else:  # 绘制在同一张图中
                current_color = next(line_color_iteration)

                # 绘制线型统计图
                plt.plot(
                    data_df.iloc[:, 0],
                    data_df.iloc[:, 1],
                    color=current_color,
                    linestyle=line_style,
                    linewidth=line_width,
                    marker=marker,
                    markersize=marker_size,
                    markerfacecolor=marker_face,
                    markeredgewidth=marker_edge_width,
                    markevery=marker_every,
                    zorder=1,
                    alpha=alpha,
                    label=title,
                )

                # 填充折线图下方的区域
                if fill_area:
                    plt.fill_between(
                        x=data_df.iloc[:, 0], y1=data_df.iloc[:, 1], color=current_color, alpha=fill_alpha
                    )

                plt.autoscale()

                # 使用条件表达式来设置边界
                x_lower_limit = x_min if (x_min is not None) else x_min_global
                x_upper_limit = x_max if (x_max is not None) else x_max_global
                y_lower_limit = y_min if (y_min is not None) else y_min_global
                y_upper_limit = y_max if (y_max is not None) else y_max_global

                plt.xlim((x_lower_limit, x_upper_limit))
                plt.ylim((y_lower_limit, y_upper_limit))

                if custom_xticks is not None:
                    plt.xticks(custom_xticks)
                if custom_yticks is not None:
                    plt.yticks(custom_yticks)

            if value_labels:
                # Offset in points. 缩放数据坐标时保持标签和标记间距。
                if label_every < 1:
                    raise ValueError("label_every 必须是正整数")
                for vx, vy in zip(xs[::label_every], ys[::label_every]):
                    if np.isfinite(vy):
                        plt.annotate(
                            value_format.format(vy),
                            (vx, vy),
                            xytext=label_offset,
                            textcoords="offset points",
                            ha="center",
                            va="bottom",
                            fontsize=self.style.font.note,
                        )
            # 获取 xlabel_original & ylabel_original
            xlabel_original, ylabel_original = data_df.columns[:2].tolist()

            # X 轴标题
            if x_label is not None:
                xlabel_plot = x_label
            else:
                xlabel_plot = xlabel_original

            # Y 轴标题
            if y_label is not None:
                ylabel_plot = y_label
            else:
                ylabel_plot = ylabel_original

            # 展示线条注解
            if show_label:
                plt.legend(prop=self.font_legend)

            # 网格
            plt.gca()._requested_grid = show_grid
            plt.grid(show_grid)

            # 设置坐标轴字体
            if image_title != "":
                plt.title(image_title, fontdict=self.font_title)
            plt.xlabel(xlabel_plot, fontdict=self.font_title)
            plt.ylabel(ylabel_plot, fontdict=self.font_title)

            # 标注索引
            if target_index is not None:
                from ...annotations.labels import mark_indices

                mark_indices(plt.gca(), data_df, target_index, annotate_text, self.style.font.note)

            # 背景
            if background_color is not None:
                # 调用函数加背景，防止刻度被锁住
                self.change_imshow(
                    background_color=background_color,
                    background_transparency=background_transparency,
                    show_in_one=show_in_one,
                    x_min=np.float64(x_lower_limit),
                    x_max=np.float64(x_upper_limit),
                    y_min=np.float64(y_lower_limit),
                    y_max=np.float64(y_upper_limit),
                )

                # 如果 show_in_one，将 background_color 设置为 None，防止多次加背景
                if show_in_one:
                    background_color = None

            plt.xticks(
                fontfamily=self.font_ticket["family"],
                fontweight=self.font_ticket["weight"],
                fontsize=self.font_ticket["size"],
                rotation=x_rotation,
            )
            plt.yticks(
                fontfamily=self.font_ticket["family"],
                fontweight=self.font_ticket["weight"],
                fontsize=self.font_ticket["size"],
                rotation=y_rotation,
            )

            # 显示标记

            # 添加标记
            if x_marker_range is not None:
                x_indices = []
                if isinstance(x_marker_range, list):  # 闭区间
                    for i in range(len(xs)):
                        if x_marker_range[0] <= xs[i] <= x_marker_range[1] and i % x_marker_interval == 0:
                            x_indices.append(i)
                elif isinstance(x_marker_range, tuple):  # 开区间
                    x_indices = []
                    for i in range(len(xs)):
                        if x_marker_range[0] < xs[i] < x_marker_range[1] and i % x_marker_interval == 0:
                            x_indices.append(i)

                # 标记符合 X 范围的点
                plt.scatter(
                    np.array(xs)[x_indices],
                    np.array(ys)[x_indices],
                    marker=x_marker,  # 设置标记的符号
                    s=x_marker_size,  # 设置标记的大小
                    facecolor="none",  # 使标记内部为空心
                    edgecolors=x_marker_color,  # 设置标记的颜色
                    zorder=2,
                )  # 设置权重

            if y_marker_range is not None:
                y_indices = []
                if isinstance(y_marker_range, list):  # 闭区间
                    for i in range(len(ys)):
                        if y_marker_range[0] <= ys[i] <= y_marker_range[1] and i % y_marker_interval == 0:
                            y_indices.append(i)
                elif isinstance(y_marker_range, tuple):  # 开区间
                    y_indices = []
                    for i in range(len(ys)):
                        if y_marker_range[0] < ys[i] < y_marker_range[1] and i % y_marker_interval == 0:
                            y_indices.append(i)

                # 标记符合 Y 范围的点
                plt.scatter(
                    np.array(xs)[y_indices],
                    np.array(ys)[y_indices],
                    marker=y_marker,  # 设置标记的符号
                    s=y_marker_size,  # 设置标记的大小
                    facecolor="none",  # 使标记内部为空心
                    edgecolors=y_marker_color,  # 设置标记的颜色
                    zorder=2,
                )  # 设置权重

            if expression is not None:
                expr = sympify(expression)
                x_sym = symbols("x")
                y_sym = symbols("y")
                expression_indices = []

                for i in range(len(xs)):
                    if expr.subs([(x_sym, xs[i]), (y_sym, ys[i])]) and i % expression_marker_interval == 0:
                        expression_indices.append(i)

                # 标记符合表达式的点
                plt.scatter(
                    np.array(xs)[expression_indices],
                    np.array(ys)[expression_indices],
                    marker=expression_marker,  # 设置标记的符号
                    s=expression_marker_size,  # 设置标记的大小
                    facecolor="none",  # 使标记内部为空心
                    edgecolors=expression_marker_color,  # 设置标记的颜色
                    zorder=4,
                )  # 设置权重

            # 找到最大值和最小值的索引
            if max_show:
                max_index = np.argmax(ys)
                plt.scatter(
                    xs[max_index],
                    ys[max_index],
                    marker=max_show_marker,  # 设置标记的符号
                    color=max_show_color,  # 设置标记的大小
                    s=max_show_size,  # 使标记内部为空心
                    label=max_show_label,  # 设置标记的颜色
                    zorder=3,
                )  # 设置权重
                if max_show_text:
                    # 在最大值附近添加最大值的大小文本标签
                    plt.text(
                        xs[max_index],
                        ys[max_index],
                        s=f"Max Value: {ys[max_index]:.2f}",
                        ha="center",
                        va="bottom",
                        color="red",
                        fontname=self.font_legend["family"],
                        weight=self.font_legend["weight"],
                        fontsize=self.font_legend["size"],
                    )

            if min_show:
                min_index = np.argmin(ys)
                plt.scatter(
                    xs[min_index],
                    ys[min_index],
                    marker=min_show_marker,  # 设置标记的符号
                    color=min_show_color,  # 设置标记的大小
                    s=min_show_size,  # 使标记内部为空心
                    label=min_show_label,  # 设置标记的颜色
                    zorder=3,
                )  # 设置权重
                if min_show_text:
                    # 在最小值附近添加最大值的大小文本标签
                    plt.text(
                        xs[min_index],
                        ys[min_index],
                        s=f"Min Value: {ys[min_index]:.2f}",
                        ha="left",
                        va="bottom",
                        color="red",
                        fontname=self.font_legend["family"],
                        weight=self.font_legend["weight"],
                        fontsize=self.font_legend["size"],
                    )

            if (max_show is True and max_show_label is not None) or (
                min_show is True and min_show_label is not None
            ):
                # 显示图例
                plt.legend(prop=self.font_legend)

            # 反转 X 轴或 Y 轴
            if invert_x:
                plt.gca().invert_xaxis()
            if invert_y:
                plt.gca().invert_yaxis()

            plt.tight_layout()  # 调整

            if not show_in_one:
                self._save(line_save_path, title + ".png", dpi)

                # 判断是否显示图像
                self._finish(show)

        if show_in_one:
            self._save(line_save_path, "Image.png", dpi)

            # 判断是否显示图像
            self._finish(show)

        return None
