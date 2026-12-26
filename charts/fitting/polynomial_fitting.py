# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import Optional, Union

import numpy as np
from matplotlib import pyplot as plt

from ...core.base import PlotBase, drawing


class FittingPolynomialFitting(PlotBase):
    """绘图入口 polynomial_fitting。数据格式与同名示例一致。"""

    @drawing
    def polynomial_fitting(
        self,
        data_dic: Optional[dict] = None,
        degree: int = 3,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        show_legend: bool = True,
        show_grid: bool = False,
        show_formula: bool = True,
        colors: all = None,
        **kwargs,
    ) -> str:
        """
        此方法用于绘制单自变量单因变量拟合图像，并给出拟合公式
        This method is used to draw the fitting image of single independent variable and single dependent variable,
        and give the fitting formula.

        注意：输入 dict 应当至少有两列，第一列为 X，第二列为 Y
        Attention: The dict should have at least two columns, with the first column X and the second column Y.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param degree: (int) 多项式拟合的最高阶数，默认为 3
        :param save_path: (str) 图片的保存路径
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) X 轴的标题
        :param y_label: (str) Y 轴的标题
        :param show_legend: (bool) 是否绘制图例，默认为 True
        :param show_grid: (bool) 是否绘制网格，默认为 False
        :param show_formula: (bool) 是否打印拟合公式，默认为 True
        :param colors: (list) 绘制的颜色
        :param kwargs: plot 方法中的关键字参数

        :return fitted_formula: (str) 拟合公式，带有具体的拟合参数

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
        if colors is not None:
            color_palette = iter(colors)
        else:
            color_palette = iter(self.color_palette)

        if x_label is None:
            x_label = self.x_label if self.x_label is not None else "X"

        if y_label is None:
            y_label = self.y_label if self.y_label is not None else "Y"

        # 关键字参数初始化
        image_title = kwargs.pop("title", None)
        width_height = kwargs.pop("width_height", (6, 4.5))

        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        if len(data_dic) != 1:
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"The dictionary must contain exactly one key-value pair."
            )

        # 解包并检查数据，然后进行拟合

        # 获取数据
        title = list(data_dic.keys())[0]
        data_df = list(data_dic.values())[0]

        # 确保 DataFrame 有至少两列，第一列为 X，第二列为 Y
        if data_df.shape[1] < 2:
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"The DataFrame of input dict should have at least two columns."
            )

        # 从 DataFrame 提取数据
        x_values = data_df.iloc[:, 0].values
        y_values = data_df.iloc[:, 1].values

        # 多项式拟合，计算参数
        poly_coeffs = np.polyfit(x_values, y_values, degree)
        poly_func = np.poly1d(poly_coeffs)  # 绘制拟合曲线

        # 绘制图像

        # 创建画布
        plt.figure(figsize=width_height, dpi=200)

        # 绘制原始数据
        current_color = next(color_palette)
        plt.scatter(x_values, y_values, label="Original Data", color=current_color)

        # 绘制拟合后的数据
        current_color = next(color_palette)
        plt.plot(x_values, poly_func(x_values), label="Fitting Data", color=current_color, **kwargs)

        # 只有当 show_legend 为 True 时才会有图例
        if show_legend:
            plt.legend(prop=self.font_legend)
        else:
            plt.legend().remove()

        plt.grid(show_grid)  # 绘制网格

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

        # 打印公式

        # 构建拟合后的公式
        fitted_formula = "Y="
        for i, coeff in enumerate(poly_coeffs):
            if i != len(poly_coeffs) - 1:
                fitted_formula += f"{coeff:.4f}*X^{degree - i} + "
            else:
                fitted_formula += f"{coeff:.4f}"

        if show_formula:
            # 构建原始公式
            original_formula = "Y=" + " + ".join([f"a{i}*X^{degree - i}" for i in range(degree)] + ["a0"])

            print(f"Original formula: \033[34m{original_formula}\033[0m")
            print(f"The fitting formula of \033[33m{title}\033[0m is: \033[95m{fitted_formula}\033[0m")

        return fitted_formula
