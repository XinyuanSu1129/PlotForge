# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import Optional, Union

import matplotlib.colors as mcolors
import numpy as np
import scipy.stats as stats
import seaborn as sns
from matplotlib import pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import ListedColormap, Normalize
from scipy.stats import gaussian_kde

from ...core.base import PlotBase, drawing


class DistributionDistributions(PlotBase):
    """绘图入口 plot_ridge、plot_qq、plot_distribution。数据格式与同名示例一致。"""

    @drawing
    def plot_ridge(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        bar_label: Optional[str] = None,
        colors: all = None,
        overlap: float = 1,
        show_bar: bool = True,
        custom_order: Optional[list] = None,
        bar_ticks: Union[list, tuple, None] = None,
        x_range: Union[list, tuple, None] = None,
        **kwargs,
    ) -> None:
        """
        绘制山脊图，并可以调节横坐标，自定义纵坐标，还可以添加色条。数据要求只有两列，其中第一列为数据值，第二列为标识 category
        Draw the ridge map, adjust the horizontal coordinate, customize the vertical coordinate,
        and also add color bars. The data requires the first column to identify the column

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: 保存路径，若无赋值则用初始化中的 self.save_path
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) 横坐标的标题，若无赋值则会显示 self.x_label，若仍无赋值则显示 'X'
        :param y_label: (str) 纵坐标的标题，若无赋值则会显示 self.y_label，若仍无赋值则显示 'Y'
        :param bar_label: (str) 色条的标题，若无赋值则显示 'Intensity'，只有 show_bar == True 时才有意义
        :param colors: (str) 颜色色系的名称，建议用渐变色调色板
        :param overlap: (float) 峰面积的大小，默认为 1
        :param show_bar: (bool) 是否显示色条，默认为 True
        :param custom_order: (list) 自定义显示山脊的顺序，从上至下
        :param bar_ticks: (list / tuple) 自定义色条刻度标签，只有 show_bar == True 时才有意义
        :param x_range: (list / tuple) X 轴的最大最小值，需要两项同时输入
        :param kwargs: 绘制山脊图时的关键字参数

        --- **kwargs ---

        - width_height: (tuple) 图片的宽度和高度，默认为 (6.5, 5)

        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴和色条刻度的旋转角度
        """

        size = kwargs.pop("width_height", (6.5, 5))
        xr = kwargs.pop("x_rotation", 0) or 0
        yr = kwargs.pop("y_rotation", 0) or 0
        bw = kwargs.pop("bw_method", None)
        for title, df in self._frames(data_dic).items():
            value, group = df.columns[:2]
            order = list(df[group].dropna().unique() if custom_order is None else custom_order)
            n = len(order)
            labels = order if bar_ticks is None else list(bar_ticks)
            if not n or len(labels) != n:
                raise ValueError("每个类别需要一个刻度标签")
            palette = (
                sns.color_palette(colors or "viridis", n)
                if not isinstance(colors, mcolors.Colormap)
                else colors(np.linspace(0, 1, n))
            )
            lo, hi = df[value].min(), df[value].max()
            pad = max((hi - lo) * 0.15, 1e-8)
            grid = np.linspace(*(x_range if x_range is not None else (lo - pad, hi + pad)), 512)
            fig, ax = plt.subplots(figsize=size, layout="constrained")
            for i, key in enumerate(order):
                sample = df.loc[df[group] == key, value].dropna()
                if sample.nunique() < 2:
                    raise ValueError(f"{key} 至少需要两个不同的数值")
                density = gaussian_kde(sample, bw_method=bw)(grid)
                base = n - 1 - i
                top = base + overlap * density / max(density.max(), np.finfo(float).tiny)
                ax.fill_between(grid, base, top, color=palette[i], zorder=i * 2 + 1, **kwargs)
                ax.plot(grid, top, color="black", lw=0.8, zorder=i * 2 + 2)
            ax.set(xlabel=x_label or self.x_label or value, xlim=(grid[0], grid[-1]))
            ax.tick_params(axis="x", labelrotation=xr)
            if show_bar:
                ax.set_yticks([])
                scale = ScalarMappable(norm=Normalize(-0.5, n - 0.5), cmap=ListedColormap(palette[::-1]))
                bar = fig.colorbar(scale, ax=ax, ticks=range(n), label=bar_label or "Intensity")
                bar.ax.set_yticks(range(n), labels[::-1], rotation=yr)
            else:
                ax.set_yticks(range(n), labels[::-1], rotation=yr)
                ax.set_ylabel(y_label or self.y_label or group)
            self._save(save_path, str(title) + ".png", dpi)
            self._finish()

    @drawing
    def plot_qq(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        column_index: int = 1,
        color_dot: Union[str, tuple, None] = None,
        color_line: Union[str, tuple, None] = None,
        markersize: float = 8,
        linewidth: float = 2,
        show_label: bool = True,
        **kwargs,
    ) -> None:
        """
        用于绘制Q-Q图，来检验样品是否符合正态分布
        It is used to draw Q-Q plots to test whether the sample conforms to the normal distribution.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: 保存路径，若无赋值则用初始化中的 self.save_path
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) 横坐标的标题，若无赋值则会显示 self.x_label，若仍无赋值则显示 'Theoretical quantiles'
        :param y_label: (str) 纵坐标的标题，若无赋值则会显示 self.y_label，若仍无赋值则显示 'Sample quantiles'
        :param column_index: (int) 用于检验哪一列的数据，默认为 1
        :param color_dot: (str / tuple) 散点的颜色，默认为蓝色，'#0000FF'
        :param color_line: (str / tuple) 散点的颜色，默认为红色，'#FF0000'
        :param markersize: (float) 散点的大小，默认为8
        :param linewidth: (float) 线条的宽度，默认为 2
        :param show_label: (bool) 是否显示图例，默认为 True
        :param kwargs: 绘制 Q-Q 图时的关键字参数

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值

        - custom_xticks: (list) 自定义 X 轴刻度
        - custom_yticks: (list) 自定义 Y 轴刻度
        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴刻度的旋转角度
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        if x_label is None:
            x_label = "Theoretical quantiles"

        if y_label is None:
            y_label = "Sample quantiles"

        # 原数据的颜色
        if color_dot is None:
            color_dot = self.color_palette[0]  # 蓝色

        # 正态分布曲线的颜色
        if color_line is None:
            color_line = self.color_palette[1 % len(self.color_palette)]  # 红色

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

        for title, data_df in data_dic.items():
            # 检查索引是否在 DataFrame 的列数范围内
            if column_index < 0 or column_index >= len(data_df.columns):
                class_name = self.__class__.__name__  # 获取类名
                method_name = inspect.currentframe().f_code.co_name  # 获取方法名
                raise ValueError(
                    f"\033[95mIn {method_name} of {class_name}\033[0m, "
                    f"The index '{column_index}' is outside the scope of the DataFrame column"
                )

            # 提取列数据
            data = data_df.iloc[:, column_index]

            # 生成 QQ 图
            fig = plt.figure(figsize=width_height, dpi=200)
            ax = fig.add_subplot(111)
            (osm, osr), (slope, intercept, r) = stats.probplot(data, dist="norm", plot=None)

            # 绘制 QQ 图的点，黑色外圈和内圈
            ax.plot(
                osm,
                osr,
                "o",
                color="black",
                markerfacecolor=color_dot,
                markersize=markersize,
                label="sample quantiles",
            )

            # 绘制拟合线，暗红色
            line = slope * osm + intercept
            ax.plot(osm, line, color=color_line, linewidth=linewidth, label="line of best fit")

            # 设置刻度限制
            plt.xlim((x_min, x_max))
            plt.ylim((y_min, y_max))

            # X 轴刻度
            if custom_xticks is not None:
                ax.set_xticks(custom_xticks)

            # Y 轴刻度
            if custom_yticks is not None:
                ax.set_yticks(custom_yticks)

            # 设置 X 和 Y 轴的标签
            ax.set_xlabel(x_label, fontdict=self.font_title)
            ax.set_ylabel(y_label, fontdict=self.font_title)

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
                column_name = data_df.columns[column_index]
                plt.title(column_name, fontdict=self.font_title)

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

    @drawing
    def plot_distribution(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        dpi: int = 600,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        density: bool = True,
        bins: Union[str, int] = "auto",
        color_data: Union[str, tuple, None] = None,
        color_kde: Union[str, tuple, None] = None,
        color_normal: Union[str, tuple, None] = None,
        show_label: bool = True,
        **kwargs,
    ) -> None:
        """
        绘制 DataFrame 中单列数据的概率分布直方图，并添加正态分布曲线。注意该方法只接收只有一列的 DataFrame 表格
        Plot the probability distribution histogram for a single column of data in the DataFrame
        and add a normal distribution curve. Note that this method accepts only a DataFrame table with only one column.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: 保存路径，若无赋值则用初始化中的 self.save_path
        :param dpi: (int) 保存图片的精度，默认为 600
        :param x_label: (str) 横坐标的标题，若无赋值则会显示 self.x_label，若仍无赋值则显示 'Density' or 'Count' (依据情况)
        :param y_label: (str) 纵坐标的标题，若无赋值则会显示 self.y_label，若仍无赋值则显示 'Data'
        :param density: (bool) 是否为概率密度图，否为计数图，默认为 True
        :param bins: (int) 直方图的分格数量，默认为自动调节
        :param color_data: (str / tuple) 原数据绘制成的线的颜色，默认为天蓝色 ('#87CEEB')
        :param color_kde: (str / tuple) 核密度曲线的颜色，默认为深蓝色 ('#00008B')，只有 density == True 时才有意义
        :param color_normal: (str / tuple) 正太分布曲线的颜色，默认为红色 ('#FF0000')，只有 density == True 时才有意义
        :param show_label: (bool) 是否显示图例，默认为 True
        :param kwargs: 绘制概率分布图时的关键字参数

        --- **kwargs ---

        - title: (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为 True
        - width_height: (tuple) 图片的宽度和高度，默认为 (6, 4.5)

        - x_rotation: (float) X 轴刻度的旋转角度
        - y_rotation: (float) Y 轴和色条刻度的旋转角度
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        if x_label is None:
            x_label = "Data"

        if y_label is None:
            y_label = "Density" if density else "Count"

        # 原数据的颜色
        if color_data is None:
            color_data = "#6FB9D6"  # 天蓝色

        # 正态分布曲线的颜色
        if color_kde is None:
            color_kde = self.color_palette[0]  # 暗蓝色

        # 正态分布曲线的颜色
        if color_normal is None:
            color_normal = self.color_palette[1 % len(self.color_palette)]  # 红色

        # 关键字参数初始化
        image_title = kwargs.pop("title", True)
        width_height = kwargs.pop("width_height", (6, 4.5))

        x_rotation = kwargs.pop("x_rotation", None)
        y_rotation = kwargs.pop("y_rotation", None)

        for title, data_df in data_dic.items():
            # 检查并删除 Category_Index 列
            if self.Category_Index in data_df.columns:
                data_df = data_df.drop(columns=self.Category_Index)

            # 检查 Dataframe 是否只有一列
            if data_df.shape[1] != 1:
                class_name = self.__class__.__name__  # 获取类名
                method_name = inspect.currentframe().f_code.co_name  # 获取方法名
                raise ValueError(
                    f"\033[95mIn {method_name} of {class_name}\033[0m, "
                    f"The DataFrame should contain only one column of data."
                )

            plt.figure(figsize=width_height)

            # 绘制直方图
            sns.histplot(
                data_df.iloc[:, 0],  # 提取数据列，否则会导致 bug：颜色无法正常更换
                kde=False,  # 不自动绘制，因为会有 bug，在下面代码中已手动绘制
                stat="density" if density else "count",
                linewidth=1,
                bins=bins,
                color=color_data,
                label="Original data",
                **kwargs,
            )

            # 计算概率时，手动计算 KDE，KDE 是 Kernel Density Estimation（核密度估计）
            if density:
                data = data_df.iloc[:, 0]  # 提取第一列作为一维数组
                kde = gaussian_kde(data)  # 提取第一列作为一维数组
                x_range = np.linspace(start=data.min(), stop=data.max(), num=1000)
                kde_values = kde(x_range)

                # 手动绘制 KDE 曲线
                plt.plot(x_range, kde_values, color=color_kde, lw=2, label="Fitting curve")

            mean = data_df.mean().item()  # 提取单个数值
            std = data_df.std().item()  # 提取单个数值

            # 如果 density 为 True，则添加正态分布曲线
            if density:
                xmin, xmax = plt.xlim()
                x = np.linspace(start=xmin, stop=xmax, num=100)
                p = np.exp(-((x - mean) ** 2 / (2 * std**2)))
                p = p / (std * np.sqrt(2 * np.pi))
                plt.plot(x, p, color=color_normal, linewidth=2, label="Normal distribution")

            # 设置标题
            if isinstance(image_title, str):
                plt.title(
                    image_title + ": mean = {:.2f}, std = {:.2f}".format(mean, std), fontdict=self.font_title
                )
            elif image_title is True:
                plt.title(title + ": mean = {:.2f}, std = {:.2f}".format(mean, std), fontdict=self.font_title)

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
