# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import Callable, Optional, Union

import numpy as np
from matplotlib import pyplot as plt
from scipy.optimize import curve_fit

from ...core.base import PlotBase, drawing


class FittingUnivariateFitting(PlotBase):
    """绘图入口 univariate_fitting。数据格式与同名示例一致。"""

    @drawing
    def univariate_fitting(
        self,
        data_dic: Optional[dict] = None,
        function_model: Optional[Callable] = None,
        lower: Optional[list] = None,
        upper: Optional[list] = None,
        p0: Optional[list] = None,
        evaluation: Optional[int] = 1000,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        show_legend: bool = True,
        show_grid: bool = False,
        show_parameter: bool = True,
        colors: all = None,
        **kwargs,
    ) -> str:
        """
        此方法用于绘制单自变量单因变量拟合图像，并给出拟合公式
        This method is used to draw the fitting image of single independent variable and single dependent variable,
        and give the fitting formula.

        注意：
        1.  输入 DataFrame 应当至少有两列，第一列为 X，第二列为 Y
        2.  输入的 function_model 必需有且只有一个变量参数，且只能在第一个位置

        Note:
        1.  The DataFrame should have at least two columns, with the first column X and the second column Y;
        2.  The input function_model must have only one variable parameter, and it can only be in the first position.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param function_model: (Callable) 进行拟合的函数，此项必需输入
        :param lower: (list) 对应参数拟合的最小值，如为负无穷大则输入 None，默认均为负无穷大
        :param upper: (list) 对应参数拟合的最大值，如为正无穷大则输入 None，默认均为正无穷大
        :param p0: (list) 对应参数开始拟合的点
        :param evaluation: (int) 进行拟合的次数，数值越大则进行拟合次数越多，时间也越长，默认为 1000 次
        :param save_path: (str) 图片的保存路径
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) X 轴的标题
        :param y_label: (str) Y 轴的标题
        :param show_legend: (bool) 是否绘制图例，默认为 True
        :param show_grid: (bool) 是否绘制网格，默认为 False
        :param show_parameter: (bool) 是否打印拟合的参数，默认为 True
        :param colors: (list) 绘制的颜色
        :param kwargs: curve_fit 方法中的关键字参数

        :return fitted_formula: (str) 拟合公式，带有具体的拟合参数

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度

        - ftol: (float) 是相对误差容忍度，用于确定函数值（即拟合的目标函数）的变化量
                如果连续迭代中目标函数的变化量小于 ftol 设定的阈值，算法会认为已经达到了足够的精度，从而停止迭代
        - xtol: (float) 是相对于自变量的容忍度。它决定了算法在自变量（即拟合参数）的变化上的敏感度
                如果连续迭代中参数的变化小于 xtol 指定的阈值，那么算法会认为参数已经足够接近最优解，进而停止迭代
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

        if not callable(function_model):
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"The 'function_model' argument must be a callable (function)."
            )

        # 从 DataFrame 提取数据
        x_values = data_df.iloc[:, 0].values
        y_values = data_df.iloc[:, 1].values

        # 获取函数的签名
        signature = inspect.signature(function_model)
        # 计算参数数量 (减去第一个自变量参数)
        num_parameters = len(signature.parameters) - 1

        # 创建边界
        if lower is None:
            lower_bound = [-np.inf] * num_parameters
        else:
            lower_bound = [-np.inf if x is None else x for x in lower]  # 将列表中的 None 替换为 np.inf

        if upper is None:
            upper_bound = [np.inf] * num_parameters
        else:
            upper_bound = [np.inf if x is None else x for x in upper]  # 将列表中的 None 替换为 np.inf

        # 使用 curve_fit 进行模型拟合
        fit_results = curve_fit(
            f=function_model,
            xdata=x_values,
            ydata=y_values,
            p0=p0,
            bounds=(lower_bound, upper_bound),
            maxfev=evaluation,
            **kwargs,
        )

        popt = fit_results[0]  # 进行拟合的关键参数
        # pcov = fit_results[1]  # 进行评估的关键参数

        # 绘制拟合曲线
        x_smooth = np.linspace(x_values.min(), x_values.max(), 1000)
        y_fit = function_model(x_smooth, *popt)

        # 绘制图像

        # 创建画布
        plt.figure(figsize=width_height, dpi=200)

        # 绘制原始数据
        current_color = next(color_palette)
        plt.scatter(x_values, y_values, label="Original Data", color=current_color)

        # 绘制拟合后的数据
        current_color = next(color_palette)
        plt.plot(x_smooth, y_fit, label="Fitted Curve", color=current_color)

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

        # 打印优化的参数值
        param_values = ", ".join(  # 警告为 IDE 误解
            [
                f"\033[34m{name}\033[0m=\033[32m{value:.6f}\033[0m"
                for name, value in zip(function_model.__code__.co_varnames[1:], popt)
            ]
        )

        # 使用拟合参数生成预测值
        y_pred = function_model(x_values, *popt)

        # 计算 R² 值
        rss = np.sum((y_values - y_pred) ** 2)
        tss = np.sum((y_values - np.mean(y_values)) ** 2)
        r_squared = 1 - (rss / tss)

        # 打印参数
        if show_parameter:
            print(f"For \033[33m{title}\033[0m, Optimized parameters: {param_values}", end=", ")
            print(f"\033[31mR_squared\033[0m=\033[31m{r_squared:.6f}\033[0m")

        return param_values
