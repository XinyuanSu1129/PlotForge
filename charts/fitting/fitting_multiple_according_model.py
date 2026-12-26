# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import List, Optional, Union

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import ElasticNet, Lasso, LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

from ...core.base import PlotBase, drawing


class FittingFittingMultipleAccordingModel(PlotBase):
    """绘图入口 fitting_multiple_according_model。数据格式与同名示例一致。"""

    @drawing
    def fitting_multiple_according_model(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        fitting_method: str = "polynomial",
        content_list: Optional[List[str]] = None,
        x_list: Optional[list] = None,
        add_zero: bool = False,
        x_start: Optional[float] = None,
        x_end: Optional[float] = None,
        show_legend: bool = False,
        show_grid: bool = True,
        show_parameter: bool = True,
        colors: Union[tuple, list, None] = None,
        **kwargs,
    ) -> None:
        """
        根据模型绘制多条拟合曲线
        Multiple fit curves are drawn according to the model.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: (str) 图片的保存路径
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) X 轴的标题
        :param y_label: (str) Y 轴的标题
        :param fitting_method: (str) 拟合方式，默认为多项式拟合
        :param content_list: (list) legend() 显示的名称，如果不想显示某条曲线，则将其命名为 None，默认为原数据的 row 索引
        :param x_list: (list) 曲线的公共横坐标，默认为原数据的列名
        :param add_zero: (bool) 在第一个数据前加 (0, 0)，默认为不添加
        :param x_start: (float) 预测曲线的起始点
        :param x_end: (float) 预测曲线的终点
        :param show_legend: (bool) 是否绘制图例，默认为 False
        :param show_grid: (bool) 是否显示背景网格，默认为 True
        :param show_parameter: (bool) 是否打印拟合的参数，只有多项式回归和线性回归可以打印公式，默认为 True
        :param colors: (tuple / list) 绘制图片线条和散点的颜色
        :param kwargs: 模型中的关键字参数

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

        # 数据拟合

        # 数据表格整理
        result_dict = {}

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

            elif content_list is None:  # content_list 为 None 的情况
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

            elif x_list is None:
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

            # 遍历每一行
            for idx, row in df.iterrows():
                # 不添加 (0, 0)
                if not add_zero:
                    data_df = pd.DataFrame({x_label: x_list, y_label: row.values.tolist()})

                # 在每行的开头加一行 (0, 0)
                else:
                    data_df = pd.DataFrame({x_label: [0] + x_list, y_label: [0] + row.values.tolist()})

                if content_list is not None:
                    # 将数据 DataFrame 存入 dict
                    key_dict[content_list[idx]] = data_df

            # 将当前标题的数据 dict 存入最终结果 dict
            result_dict[key] = key_dict

        # 绘制图像

        for title, single_dic in result_dict.items():
            plt.figure(figsize=width_height, dpi=200)

            # 查看是否给出绘图颜色
            if colors is not None:
                color_palette = iter(colors)
            else:
                color_palette = iter(self.color_palette)

            for data_df_title, data_df in single_dic.items():
                x = data_df.iloc[:, 0].values.reshape(-1, 1)
                y = data_df.iloc[:, 1].values

                # 多项式回归
                if fitting_method == "polynomial":
                    # 可以输入 degree (**kwargs)，来改变拟合阶数，默认为 2
                    model = make_pipeline(PolynomialFeatures(**kwargs), LinearRegression())

                # 线性回归
                elif fitting_method == "line":
                    model = LinearRegression(**kwargs)

                # 岭回归
                elif fitting_method == "ridge":
                    model = Ridge(**(dict(alpha=1.0) | kwargs))  # alpha 参数控制正则化的强度

                # 套索回归
                elif fitting_method == "lasso":
                    model = Lasso(**(dict(alpha=1.0) | kwargs))  # alpha 参数控制正则化的强度

                # 弹性回归
                elif fitting_method == "elastic":
                    model = ElasticNet(
                        **(dict(alpha=1.0, l1_ratio=0.5) | kwargs)
                    )  # alpha 控制正则化强度，l1_ratio 控制混合率

                # 支持向量回归
                elif fitting_method == "vector":
                    model = SVR(
                        **(dict(kernel="rbf") | kwargs)
                    )  # 还可以选择其他核函数，'linear', 'poly', 'rbf', 'sigmoid'

                # 决策树回归
                elif fitting_method == "tree":
                    model = DecisionTreeRegressor(**(dict(max_depth=5) | kwargs))  # max_depth 控制决策树的深度

                # 随机森林回归
                elif fitting_method == "forest":
                    model = RandomForestRegressor(**(dict(n_estimators=100) | kwargs))

                else:
                    # 判断是否可行
                    class_name = self.__class__.__name__  # 获取类名
                    method_name = inspect.currentframe().f_code.co_name  # 获取方法名
                    available_methods = [
                        "polynomial",
                        "line",
                        "ridge",
                        "lasso",
                        "elastic",
                        "vector",
                        "tree",
                        "forest",
                    ]
                    raise ValueError(
                        f"\033[95mIn {method_name} of {class_name}\033[0m, "
                        f"the inputted fitting_method is incorrect. "
                        f"Available methods are: {available_methods}"
                    )

                # 数据拟合
                model.fit(x, y)

                # 预测曲线的范围
                if x_start is None:
                    x_start = min(data_df.iloc[:, 0])
                if x_end is None:
                    x_end = max(data_df.iloc[:, 0])

                # 为了得到平滑的曲线，预测一系列的值
                x_range = np.linspace(start=x_start, stop=x_end, num=100).reshape(-1, 1)
                y_pred = model.predict(x_range)

                current_color = next(color_palette)

                # 绘制实际的数据点
                plt.scatter(x, y, color=current_color, label=data_df_title)

                # 绘制预测的曲线
                plt.plot(x_range, y_pred, linestyle="--", color=current_color)  # 使用颜色为线条上色

                # 打印参数
                if show_parameter:
                    print(f"For \033[33m{data_df_title}\033[0m of \033[35m{title}\033[0m", end=": ")

                    # 打印公式
                    if fitting_method == "polynomial":
                        coefs = model.named_steps["linearregression"].coef_
                        intercept = model.named_steps["linearregression"].intercept_
                        formula = f"\033[34my\033[0m = \033[32m{intercept:.2f}\033[0m + " + " + ".join(
                            [f"\033[32m{coef:.3f}*x^{i}\033[0m" for i, coef in enumerate(coefs[1:], start=1)]
                        )

                    elif fitting_method == "line":
                        # 直接提取系数和截距
                        coefs = model.coef_
                        intercept = model.intercept_
                        formula = f"y = {intercept:.2f} + " + " + ".join(
                            [f"{coef:.2f}*x^{i}" for i, coef in enumerate(coefs, start=1)]
                        )

                    else:
                        formula = None

                    print(formula, end=", ")

                    # 计算 R²
                    r_squared = model.score(x, y)
                    print(
                        f"\033[31mR_squared\033[0m of \033[94m{fitting_method}\033[0m:"
                        f" \033[31m{r_squared:.6f}\033[0m"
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

            self._finish()

        return None
