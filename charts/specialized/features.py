# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import copy
import inspect
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from pandas import DataFrame
from scipy.signal import find_peaks

from ...core.base import PlotBase, drawing


class SpecializedFeatures(PlotBase):
    """绘图入口 peak_deconvolution、get_peak、get_plateau、find_data_peaks。数据格式与同名示例一致。"""

    @drawing
    def peak_deconvolution(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        show_legend: bool = False,
        colors: Union[tuple, list, None] = None,
        standard_dic: Optional[dict] = None,
        deconvolution: Union[tuple, List[int], None] = None,
        area: Union[tuple, List[int], None] = None,
        high: Union[tuple, List[int], None] = None,
        **kwargs,
    ) -> None:
        """
        此方法用于绘制反卷积图像
        This method is used to plot a drawing deconvolution graph.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: (str) 图片的保存路径
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) X 轴的标题
        :param y_label: (str) Y 轴的标题
        :param show_legend: (bool) 是否绘制图例，默认为 False
        :param colors: (tuple / list) 绘制线条的颜色
        :param standard_dic: (dict) 标准曲线，如被赋值则在此曲线基础上进行卷积曲线绘制
        :param deconvolution: (tuple / list) 选择出峰的位置，为 None 时不进行反卷积
        :param area: (tuple / list) 反卷积峰的面积，长度需要与 deconvolution 相同
        :param high: (tuple / list) 反卷积峰的高度，长度需要与 deconvolution 相同
        :param kwargs: 绘制原始数据时的关键字参数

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

        # 判断 deconvolution, area, high 是否长度相同，不同则抛出错误
        if deconvolution is not None and not (len(deconvolution) == len(area) == len(high)):
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"deconvolution, area, and high must have the same length."
            )

        # 关键字参数初始化
        image_title = kwargs.pop("title", None)
        width_height = kwargs.pop("width_height", (6, 4.5))

        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        # 遍历 dict 以获取数据
        for title, data_df in data_dic.items():
            # 提取数据的 X 和 Y 值
            x = data_df.iloc[:, 0]
            data = data_df.iloc[:, 1]

            # 初始化重构数据数组
            reconstructed_data = np.zeros_like(data, dtype=float)

            # 设置图像大小和分辨率
            plt.figure(figsize=width_height, dpi=200)
            # 绘制原始数据
            plt.plot(x, data, label="Original Line", color=self.color_palette[0], **kwargs)

            # 初始化标准数据和标准范围
            standard_data = None
            in_standard_range = np.ones_like(data, dtype=bool)

            # 判断是否存在标准数据
            if standard_dic and title in standard_dic:
                standard_data = standard_dic[title].iloc[:, 1]
                # 获取标准数据大于 0 的范围
                in_standard_range = standard_data > 0

            # 判断是否进行反卷积
            if deconvolution is not None:
                # 循环处理每个反卷积的峰值
                for i, (peak_idx, peak_area, peak_high) in enumerate(zip(deconvolution, area, high)):
                    color = color_palette[i % len(color_palette)]
                    width = peak_area / peak_high

                    # 计算峰值数据
                    peak_data = peak_high * np.exp(-0.5 * ((x - peak_idx) / width) ** 2)

                    # 有标准数据的情况
                    if standard_data is not None:
                        # 根据标准范围更新重构数据
                        reconstructed_data[in_standard_range] += peak_data[in_standard_range]
                        # 绘制填充区域
                        plt.fill_between(
                            x,
                            peak_data + standard_data,
                            standard_data,
                            color=color,
                            alpha=0.3,
                            where=in_standard_range,
                        )

                    # 无标准数据的情况
                    else:
                        reconstructed_data += peak_data
                        plt.fill_between(x, peak_data, color=color, alpha=0.3)

                # 绘制重构的峰值数据
                plt.plot(
                    x[in_standard_range],
                    reconstructed_data[in_standard_range]
                    + (standard_data[in_standard_range] if standard_data is not None else 0),
                    label="Reconstructed Line",
                    linestyle="--",
                    color=self.color_palette[1 % len(self.color_palette)],
                )

            # 若存在标准数据，则绘制标准线
            if standard_data is not None:
                plt.plot(
                    x[in_standard_range],
                    standard_data[in_standard_range],
                    label="Standard Line",
                    linestyle="--",
                    color="grey",
                )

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

            plt.xlim(np.min(x), np.max(x))  # 设置最大和最小值

            # 只有当 show_legend 为 True 时才会有图例
            if show_legend:
                plt.legend(prop=self.font_legend)
            else:
                plt.legend().remove()

            plt.tight_layout()  # 调整布局

            # 如果提供了保存路径，则保存图像到指定路径
            self._save(save_path, title + ".png", dpi)

            self._finish()  # 显示图形

        return None

    @drawing
    def get_peak(
        self,
        data_dic: Optional[Dict[str, DataFrame]] = None,
        x_threshold: float = 0.05,
        y_threshold: float = 0.1,
        show=True,
        *,
        save_path=True,
        dpi=600,
    ) -> Dict[str, List[int]]:
        """
        确定给定数据曲线中的峰值部分，其中峰值的高度比例为可以调整整体数据，以及它所占用的水平 x_threshold
        Identify the peak sections in a given data curve, where the height proportion of the peak to
        the overall data can be adjusted, as well as the horizontal x_threshold it occupies.

        :param data_dic: (dict) key 为 title，value 为 DataFrame
        :param x_threshold: (float) 差值的搜索范围，满足条件的点应当在这个范围内达到大于 y_threshold 的要求。默认为 0.05
        :param y_threshold: (float) 区间内最大最小值的差与整个函数最大最小值的差，需要大于这个比例。默认为 0.1
        :param show: (bool)是否展示图像，默认为 True

        :return peak_dic: (dict) 输出的 dict ，key 为 title，value 为每个数据的峰值点的 X 坐标
        """

        # 将需要处理的数据赋给 data_dic
        if data_dic is not None:
            data_dic = copy.deepcopy(data_dic)
        else:
            data_dic = copy.deepcopy(self.data_dic)

        peak_dic = {}

        for title, data_df in data_dic.items():
            x = data_df.iloc[:, 0].to_numpy()
            y = data_df.iloc[:, 1].to_numpy()

            min_y = np.min(y)
            max_y = np.max(y)

            x_peaks = []
            idx = 0

            while idx < len(y) - 1:
                if y[idx + 1] <= y[idx]:  # 寻找下一个低点
                    idx += 1
                    continue

                start = idx
                while idx < len(y) - 1 and y[idx + 1] > y[idx]:
                    idx += 1

                # 验证是否满足条件的峰值
                peak_range = y[start : idx + 1]
                if np.max(peak_range) - np.min(peak_range) >= y_threshold * (max_y - min_y) and len(
                    peak_range
                ) < x_threshold * len(y):
                    x_peaks.append(x[np.argmax(peak_range) + start])

            peak_dic[title] = x_peaks
            self.peak_dic = peak_dic

            # 如果 show == True，绘制图像
            if show:
                plt.figure(dpi=200)
                plt.plot(x, y, color=self.color_palette[0])
                for x_peak in x_peaks:
                    # 设置外部颜色为亮红色
                    plt.scatter(
                        x_peak,
                        y[np.where(x == x_peak)[0][0]],
                        color=self.color_palette[1 % len(self.color_palette)],
                        s=120,
                        marker="^",
                    )

                # 展示标题
                plt.title(f"{title}")
                # 展示图像
                self._save(save_path, title + ".png", dpi)
                self._finish()

        return peak_dic

    @drawing
    def get_plateau(
        self,
        data_dic: Optional[Dict[str, DataFrame]] = None,
        x_threshold: float = 0.20,
        y_threshold: float = 0.05,
        show=True,
        *,
        save_path=True,
        dpi=600,
    ) -> Dict[str, List[tuple]]:
        """
        寻找给定数据曲线中的平台部分，可以调整平台高低与整体的比例和占横向阈值
        Identify the plateau sections in a given data curve, where the height proportion of the plateau to
        the overall data can be adjusted, as well as the horizontal x_threshold it occupies.

        :param data_dic: (dict) key 为 title，value 为 DataFrame
        :param x_threshold: (float) 平台最小的 X 轴向距离，为比例，默认为 0.1
        :param y_threshold: (float) 平台最大最小值差与函数最大最小差的比例，需要小于这个值，默认为 0.05
        :param show: (bool)是否展示图像，默认为 True

        :return fragment_dic: (dict) 输出的 dict ，key 为 title，value 为每个数据的 list 形式的平台区间的 X 坐标
        """

        # 将需要处理的数据赋给 data_dic
        if data_dic is not None:
            data_dic = copy.deepcopy(data_dic)
        else:
            data_dic = copy.deepcopy(self.data_dic)

        # 初始化最终的 dict 结果
        fragment_dic = {}

        # 对每一个 DataFrame 进行处理
        for title, data_df in data_dic.items():
            # 提取横坐标和纵坐标列
            x = data_df.iloc[:, 0].to_numpy()
            y = data_df.iloc[:, 1].to_numpy()

            # 计算纵坐标最小值和最大值
            min_y = np.min(y)
            max_y = np.max(y)

            # 初始化平台区间列表
            plateau_ranges = []

            # 遍历区间
            x_start = 0
            x_end = 1
            while x_end < len(data_df):
                # 检查区间内的最小值和最大值差是否小于阈值
                y_plateau = y[x_start:x_end]
                diff = np.max(y_plateau) - np.min(y_plateau)
                if diff < y_threshold * (max_y - min_y):
                    x_end += 1
                else:
                    if x[x_end] - x[x_start] >= x_threshold:
                        plateau_ranges.append((x[x_start], x[x_end - 1]))
                    x_start = x_end
                    x_end += 1

            if x[x_end - 1] - x[x_start] >= x_threshold:
                plateau_ranges.append((x[x_start], x[x_end - 1]))

            # 存储当前 DataFrame 的结果到 dict
            fragment_dic[title] = plateau_ranges
            self.fragment_dic = fragment_dic

            # 如果 show == True，绘制图像
            if show:
                plt.figure(dpi=200)  # 为每个图创建一个新窗口
                plt.plot(x, y, color=self.color_palette[0])
                for start_x, end_x in plateau_ranges:
                    plt.axvspan(start_x, end_x, color="#008000", alpha=0.25, linewidth=0)

                # 展示标题
                plt.title(f"{title}")
                # 展示图像
                self._save(save_path, title + ".png", dpi)
                self._finish()

        return fragment_dic

    @drawing
    def find_data_peaks(
        self,
        data_dic: Optional[Dict[str, pd.DataFrame]] = None,
        height: Optional[Union[float, Tuple[float, float]]] = None,
        distance: Optional[int] = None,
        threshold: Optional[float] = None,
        prominence: Optional[float] = None,
        width: Optional[float] = None,
        show: bool = True,
        *,
        save_path=True,
        dpi=600,
        **kwargs,
    ) -> Dict[str, List[int]]:
        """
        使用 scipy 的 find_peaks 方法，在给定的数据曲线中识别峰值部分
        Use the find_peaks method from scipy to identify peak parts in the given data curve

        :param data_dic: (dict) 数据 dict ，其中 key 为数据的标题，value 为包含数据的 DataFrame
        :param height: (float / tuple) 用于筛选峰值的高度。可以是单一数字（最小高度），None（无限制），
                       或一个包含最小和最大高度的两元素序列
        :param distance: (int) 相邻峰值之间的最小水平距离 (以样本为单位)。用于防止峰值过于接近
        :param threshold: (float) 相邻样本中峰值的最小垂直距离。此参数可以帮助忽略接近平坦部分的峰值
        :param prominence: (float) 峰值的最小突出度。突出度较高的峰值意味着这些峰值是显著的、明显的
        :param width: (float) 峰值的最小宽度 (以样本为单位)。此参数可用于筛选出基于宽度的峰值
        :param show: (bool) 是否在完成后显示每个数据曲线的图像，默认为 True
        :param kwargs: (dict) 传递给 find_peaks() 的其他参数

        :return peak_dic: (dict) 输出的 dict ，key 为数据的标题，value 为每个数据峰值的X坐标
        """

        # 将需要处理的数据赋给 data_dic
        if data_dic is not None:
            data_dic = copy.deepcopy(data_dic)
        else:
            data_dic = copy.deepcopy(self.data_dic)

        peak_dic = {}

        for title, data_df in data_dic.items():
            x = data_df.iloc[:, 0].to_numpy()
            y = data_df.iloc[:, 1].to_numpy()

            peaks, _ = find_peaks(
                y,
                height=height,
                distance=distance,
                threshold=threshold,
                prominence=prominence,
                width=width,
                **kwargs,
            )

            peak_dic[title] = x[peaks].tolist()
            self.peak_dic = peak_dic

            # 如果 show == True，则显示图像
            if show:
                plt.figure(dpi=200)
                plt.plot(x, y, color=self.color_palette[0])
                plt.scatter(
                    x[peaks], y[peaks], color=self.color_palette[1 % len(self.color_palette)], marker="^"
                )  # 高亮显示峰值
                plt.title(f"{title}")
                self._save(save_path, title + ".png", dpi)
                self._finish()

        return peak_dic
