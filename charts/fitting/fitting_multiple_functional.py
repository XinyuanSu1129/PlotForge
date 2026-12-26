# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import Callable, List, Optional, Union

import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib import pyplot as plt
from scipy.optimize import curve_fit

from ...core.base import PlotBase, drawing


class FittingFittingMultipleFunctional(PlotBase):
    """绘图入口 fitting_multiple_functional。数据格式与同名示例一致。"""

    @drawing
    def fitting_multiple_functional(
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
        content_list: Optional[List[str]] = None,
        x_list: Optional[list] = None,
        add_zero: bool = False,
        show_legend: bool = True,
        show_grid: bool = False,
        show_parameter: bool = True,
        colors: all = None,
        **kwargs,
    ) -> None:
        """
        对数据以要求的方式进行处理，然后进行曲线拟合，并可以在拟合后绘制统计学图片
        Process the data as required, then perform curve fitting, and be able to draw statistical graphs after fitting.

        注意：
        输入的 function_model 必需有且只有一个变量参数，且只能在第一个位置
        Attention:
        The input function_model must have only one variable parameter, and it can only be in the first position.

        :param data_dic: (dict) 可包含多个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param function_model: (Callable) 进行拟合的函数，默认不拟合
        :param lower: (list) 对应参数拟合的最小值，如为负无穷大则输入 None，默认均为负无穷大
        :param upper: (list) 对应参数拟合的最大值，如为正无穷大则输入 None，默认均为正无穷大
        :param p0: (list) 对应参数开始拟合的点
        :param evaluation: (int) 进行拟合的次数，数值越大则进行拟合次数越多，时间也越长，默认为 1000 次
        :param save_path: (str) 图片的保存路径
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) X 轴的标题
        :param y_label: (str) Y 轴的标题
        :param content_list: (list) legend() 显示的名称，如果不想显示某条曲线，则将其命名为 None，默认为原数据的 row 索引
        :param x_list: (list) 曲线的公共横坐标，默认为原数据的列名
        :param add_zero: (bool) 在第一个数据前加 (0, 0)，默认为 False
        :param show_legend: (bool) 是否绘制图例，默认为 True
        :param show_grid: (bool) 是否绘制网格，默认为 False
        :param show_parameter: (bool) 是否打印拟合的参数，默认为 True
        :param colors: (list) 绘制的颜色
        :param kwargs: curve_fit 方法中的关键字参数

        :return: None

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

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

        - ftol: (float) 是相对误差容忍度，用于确定函数值（即拟合的目标函数）的变化量
                如果连续迭代中目标函数的变化量小于 ftol 设定的阈值，算法会认为已经达到了足够的精度，从而停止迭代
        - xtol: (float) 是相对于自变量的容忍度。它决定了算法在自变量（即拟合参数）的变化上的敏感度
                如果连续迭代中参数的变化小于 xtol 指定的阈值，那么算法会认为参数已经足够接近最优解，进而停止迭代
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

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
        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        background_color = kwargs.pop("background_color", None)
        background_transparency = kwargs.pop("background_transparency", 0.15)

        # 数据初始化
        result_dict = {}
        x_min_global_dic = {}
        x_max_global_dic = {}
        y_min_global_dic = {}
        y_max_global_dic = {}
        for key, df in data_dic.items():
            # 使用 shape 获取 DataFrame 的行数和列数
            num_rows, num_columns = df.shape

            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名

            # 如果 content_list 被赋值，检查 content_list 的长度是否与原数据的行数一致
            if content_list is not None and not num_rows == len(content_list):
                raise ValueError(
                    f"\033[95mIn {method_name} of {class_name}\033[0m, "
                    f"content_list is not consistent with the original data, "
                    f"the original data has {num_rows} rows, "
                    f"but the length of 'content_list' is {len(content_list)}."
                )

            elif content_list is not None and num_rows == len(content_list):
                content_list = content_list

            else:  # content_list 为 None 的情况
                content_list = df.index.tolist()

            # 如果 x_list 被赋值，检查 x_list 的长度是否与原数据的列数一致
            if x_list is not None and not num_columns == len(x_list):
                raise ValueError(
                    f"\033[95mIn {method_name} of {class_name}\033[0m, "
                    f"x_list is not consistent with the original data, "
                    f"the original data has {num_columns} columns, "
                    f"but the length of 'x_list' is {len(x_list)}."
                )

            elif x_list is not None and num_columns == len(x_list):
                x_list = x_list

            else:  # x_list 为 None 的情况
                # 获取DataFrame的列名
                column_names = df.columns.tolist()

                # 将列名转换为float类型，如果无法转换则报错
                x_list = []
                for col_name in column_names:
                    try:
                        # 尝试将列名转换为float类型
                        converted_name = float(col_name)
                    except ValueError:
                        # 转换失败，报错
                        raise ValueError(
                            f"\033[95mIn {method_name} of {class_name}\033[0m, "
                            f"Unable to convert column name '{col_name}' to type float."
                        )
                    x_list.append(converted_name)

            # 创建一个新的 dict ，用于存储数据
            key_dict = {}
            for idx, row in df.iterrows():
                # 不添加 (0, 0)
                if not add_zero:
                    data_df = pd.DataFrame({x_label: x_list, y_label: row.values.tolist()})

                # 在每行的开头加一行 (0, 0)
                else:
                    data_df = pd.DataFrame({x_label: [0] + x_list, y_label: [0] + row.values.tolist()})

                if content_list is not None:
                    # 将数据 DataFrame 存入 dict
                    key_dict[content_list[int(idx)]] = data_df

            # 将当前标题的数据 dict 存入最终结果 dict
            result_dict[key] = key_dict

            # 找到每组数据的最大和最小值
            x_min_global = min(x_list)
            x_max_global = max(x_list)
            y_min_global = df.min().min()
            y_max_global = df.max().max()

            # 将提取的数据存入字典
            x_min_global_dic[key] = x_min_global
            x_max_global_dic[key] = x_max_global
            y_min_global_dic[key] = y_min_global
            y_max_global_dic[key] = y_max_global

        # 数据拟合

        # 数据初始化
        x_smooth_dic = {}
        y_fit_dic = {}
        popt_dic = {}
        # pcov_dic = {}

        for title, single_dic in result_dict.items():
            # 数据初始化
            x_smooth_single_dic = {}
            y_fit_single_dic = {}
            popt_single_dic = {}
            # pcov_single_dic = {}

            for data_df_title, data_df in single_dic.items():
                # 从 DataFrame 提取数据
                x_values = data_df.iloc[:, 0].values
                y_values = data_df.iloc[:, 1].values

                if function_model is not None:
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

                    # 拟合曲线数据
                    x_smooth = np.linspace(x_values.min(), x_values.max(), 1000)
                    y_fit = function_model(x_smooth, *popt)

                    x_smooth_single_dic[data_df_title] = x_smooth
                    y_fit_single_dic[data_df_title] = y_fit
                    popt_single_dic[data_df_title] = popt
                    # pcov_single_dic[data_df_title] = pcov

            x_smooth_dic[title] = x_smooth_single_dic
            y_fit_dic[title] = y_fit_single_dic
            popt_dic[title] = popt_single_dic
            # pcov_dic[title] = pcov_single_dic

        # 绘制图像

        for title, single_dic in result_dict.items():
            # 创建画布
            plt.figure(figsize=width_height, dpi=200)

            # 查看是否给出绘图颜色
            if colors is not None:
                color_palette = iter(colors)
            else:
                color_palette = iter(self.color_palette)

            x_smooth_single_dic = x_smooth_dic[title]
            y_fit_single_dic = y_fit_dic[title]

            for data_df_title, data_df in single_dic.items():
                # 绘制散点图，使用列名作为横坐标，对应值作为纵坐标
                current_color = next(color_palette)
                sns.scatterplot(data=data_df, x=x_label, y=y_label, color=current_color)

                # 绘制拟合后的数据
                if function_model is not None:
                    x_smooth = x_smooth_single_dic[data_df_title]
                    y_fit = y_fit_single_dic[data_df_title]
                    plt.plot(x_smooth, y_fit, label=data_df_title, color=current_color)

            # 将提取的数据存入字典
            x_min_global = x_min_global_dic[title]
            x_max_global = x_max_global_dic[title]
            y_min_global = y_min_global_dic[title]
            y_max_global = y_max_global_dic[title]

            # 使用条件表达式来设置边界
            x_lower_limit = x_min if (x_min is not None) else x_min_global
            x_upper_limit = x_max if (x_max is not None) else x_max_global
            y_lower_limit = y_min if (y_min is not None) else y_min_global
            y_upper_limit = y_max if (y_max is not None) else y_max_global

            # 背景
            if background_color is not None:
                # 调用函数加背景，防止刻度被锁住
                self.change_imshow(
                    background_color=background_color,
                    background_transparency=background_transparency,
                    show_in_one=True,
                    x_min=np.float64(x_lower_limit),
                    x_max=np.float64(x_upper_limit),
                    y_min=np.float64(y_lower_limit),
                    y_max=np.float64(y_upper_limit),
                )

            plt.xlim((x_min, x_max))
            plt.ylim((y_min, y_max))

            if custom_xticks is not None:
                plt.xticks(custom_xticks)
            if custom_yticks is not None:
                plt.yticks(custom_yticks)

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

            if show_grid:
                plt.grid(True)

            # 只有当 show_legend 为 True 时才会有图例
            if show_legend:
                plt.legend(prop=self.font_legend)
            else:
                plt.legend().remove()

            plt.tight_layout()  # 调整布局

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图像

        # 打印优化的参数值
        if function_model is not None:
            for title, single_dic in result_dict.items():
                popt_single_dic = popt_dic[title]
                # pcov_single_dic = pcov_dic[title]

                for data_df_title, data_df in single_dic.items():
                    popt = popt_single_dic[data_df_title]
                    # pcov = pcov_single_dic[data_df_title]

                    # 从 DataFrame 提取数据
                    x_values = data_df.iloc[:, 0].values
                    y_values = data_df.iloc[:, 1].values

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
                        print(f"For \033[33m{data_df_title}\033[0m of \033[35m{title}\033[0m", end=": ")
                        print(f"{param_values}", end=", ")
                        print(f"\033[31mR_squared\033[0m=\033[31m{r_squared:.6f}\033[0m")

        return None
