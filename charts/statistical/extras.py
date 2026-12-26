# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import List, Union

import numpy as np
import scipy.stats as stats
from matplotlib import pyplot as plt
from scipy.stats import norm

from ...core.base import PlotBase, drawing


class StatisticalExtras(PlotBase):
    """绘图入口 get_point_normal、calculate_std、calculate_probability。数据格式与同名示例一致。"""

    @drawing
    def get_point_normal(
        self, mean: float, std: float, number: int, show: bool = True, *, save_path=True, dpi=600
    ) -> Union[List[float], object]:
        """
        生成服从正态分布的随机点，并且可以绘制图形
        Generate random points following a normal distribution and show the graph.

        :param mean: (float) 均值
        :param std: (float) 标准差
        :param number: (int) 生成的数量
        :param show: (bool) 是否绘图，默认为是

        :return point_normal_list: (list) 生成的正态分布随机点的 list
        """

        point_normal_array = np.random.normal(mean, std, number)

        if show:
            plt.figure()
            # 绘制直方图
            plt.hist(point_normal_array, bins=200, density=True, alpha=0.7)
            plt.xlabel("Value")
            plt.ylabel("Probability Density")
            plt.title("Normal Distribution")
            plt.grid(True)
            self._save(save_path, "get_point_normal.png", dpi)
            self._finish()

        # 将 numpy 数组转换为列表
        point_normal_list = point_normal_array.tolist()

        return point_normal_list

    @drawing
    def calculate_std(
        self,
        interval_symmetric: Union[tuple, list],
        probability: float,
        show: bool = True,
        *,
        save_path=True,
        dpi=600,
    ) -> float:
        """
        根据以 0 为均值的对称区间和概率来计算标准差
        Calculate the standard deviation based on a symmetric interval with
        a mean of 0 and the corresponding probabilities.

        :param interval_symmetric: (tuple / list) 以 0 为均值的对称区间
        :param probability: (float) 概率
        :param show: (bool) 是否绘图，默认为是

        :return std: (float) 标准差
        """

        # 检查对称区间
        lower_bound, upper_bound = interval_symmetric
        if abs(lower_bound + upper_bound) > 0.0001:
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(f"033[95mIn {method_name}\033[0m, interval_symmetric is not value expected.")

        # 计算正态分布的标准差
        interval_length = upper_bound - lower_bound
        std = interval_length / (2 * norm.ppf((1 + probability) / 2))

        # 生成正态分布数据
        x = np.linspace(0 - 3 * std, 0 + 3 * std, num=100)
        y = norm.pdf(x, 0, std)

        if show:
            plt.figure()
            # 绘制正态分布曲线
            plt.plot(x, y, label=f"Mean={0}, Std={std:.3g}")
            plt.fill_between(
                x, y, where=(x >= interval_symmetric[0]) & (x <= interval_symmetric[1]), alpha=0.5, color="green"
            )
            plt.xlabel("Value")
            plt.ylabel("Probability Density")
            plt.title("Normal Distribution")
            plt.legend()
            plt.grid(True)
            self._save(save_path, "calculate_std.png", dpi)
            self._finish()

        return std

    @drawing
    def calculate_probability(
        self, mean: float, interval: Union[tuple, list], std: float, show: bool = True, *, save_path=True, dpi=600
    ) -> float:
        """
        在正态分布中，根据均值，区间和标准差来计算概率
        In a normal distribution, calculate the probability based on
        the mean, interval, and standard deviation.

        :param mean: (float) 均值
        :param interval: (tuple / list) 区间
        :param std: (float) 标准差
        :param show: (bool) 是否绘图，默认为是

        :return probability: (float) 概率
        """

        # 计算区间的上下限对应的 z-scores
        lower_z = (interval[0] - mean) / std
        upper_z = (interval[1] - mean) / std

        # 使用标准正态分布的累积分布函数计算概率
        probability = stats.norm.cdf(upper_z) - stats.norm.cdf(lower_z)

        # 生成正态分布数据
        x = np.linspace(mean - 3 * std, mean + 3 * std, num=100)
        y = stats.norm.pdf(x, mean, std)

        if show:
            plt.figure()
            # 绘制正态分布曲线
            plt.plot(x, y, label=f"Mean={mean}, Std={std:.3g}")
            plt.fill_between(x, y, where=(x >= interval[0]) & (x <= interval[1]), alpha=0.5, color="green")
            plt.xlabel("Value")
            plt.ylabel("Probability Density")
            plt.title("Normal Distribution")
            plt.legend()
            plt.grid(True)
            self._save(save_path, "calculate_probability.png", dpi)
            self._finish()

        return probability
