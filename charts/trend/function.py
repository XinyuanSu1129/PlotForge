import inspect

# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
from typing import Callable, List, Optional, Tuple, Union

import numpy as np
from matplotlib import pyplot as plt

from ...core.base import PlotBase, drawing


class TrendFunction(PlotBase):
    """绘图入口 plot_function。数据格式与同名示例一致。"""

    @drawing
    def plot_function(
        self,
        function: Optional[Callable] = None,
        x_range: Union[List[float], Tuple[float, float], None] = None,
        save_path: Union[bool, str] = True,
        **kwargs,
    ) -> None:
        """
        在指定范围内绘制给定函数的图形
        Plots the graph of a given function over a specified range.

        :param function: (Callable) 需要绘制的函数，此项为必输入项
        :param x_range: (list / tuple) 绘制函数的 X 的定义域，此项为必输入项
        :param save_path: (str) 图片的保存路径

        :return None

         --- **kwargs ---

        - dpi: (int) 保存图片的精度，默认为 600
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)
        - show_grid: (bool) 是否绘制网格，默认为 True
        - show_legend: (bool) 是否绘制图例，默认为 True

        - x_min: (float) 横坐标的最小值
        - x_max: (float) 横坐标的最大值
        - y_min: (float) 纵坐标的最小值
        - y_max: (float) 纵坐标的最大值

        - custom_xticks: (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
        - custom_yticks: (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度

        - background_color: (str) 背景色，默认无背景
        - background_transparency: (float) 背景色的透明度，只有存在背景色时才有意义，默认为 0.15
        """

        save_path = self._directory(save_path)

        # 关键字参数初始化
        width_height = kwargs.pop("width_height", (6, 4.5))
        dpi = kwargs.pop("dpi", 600)
        show_grid = kwargs.pop("show_grid", True)
        show_legend = kwargs.pop("show_legend", True)

        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)

        custom_xticks = kwargs.pop("custom_xticks", None)
        custom_yticks = kwargs.pop("custom_yticks", None)
        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        background_color = kwargs.pop("background_color", None)
        background_transparency = kwargs.pop("background_transparency", 0.15)

        if function is None:
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(f"\033[95mIn {method_name} of {class_name}\033[0m, Please enter 'function'.")

        if x_range is None:
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(f"\033[95mIn {method_name} of {class_name}\033[0m, Please enter 'x_range'.")

        # 普通函数、lambda 和可调用对象都可以绘图；保存时使用稳定的默认文件名。
        function_name = getattr(function, "__name__", type(function).__name__)
        title = "plot_function"
        x = np.linspace(x_range[0], x_range[1], 1000)
        y = function(x)

        plt.figure(figsize=width_height, dpi=200)
        plt.plot(x, y, color=self.color_palette[0], linestyle="-", linewidth=2, label=f"f(x) = {function_name}(x)")

        # 背景
        if background_color is not None:
            # 调用函数加背景，防止刻度被锁住
            self.change_imshow(
                background_color=background_color,
                background_transparency=background_transparency,
                show_in_one=False,
            )

        plt.xlim((x_min, x_max))
        plt.ylim((y_min, y_max))

        plt.grid(show_grid)

        # 只有当 show_legend 为 True 时才会有图例
        if show_legend:
            plt.legend(prop=self.font_legend)
        else:
            plt.legend().remove()

        if custom_xticks is not None:
            plt.xticks(custom_xticks)
        if custom_yticks is not None:
            plt.yticks(custom_yticks)

        # 坐标轴标题字体
        plt.xlabel(xlabel="x", fontdict=self.font_title)
        plt.ylabel(ylabel="f(x)", fontdict=self.font_title)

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

        self._finish()

        return None
