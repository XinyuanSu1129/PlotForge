# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from typing import Dict, Optional, Union

import matplotlib.transforms as transforms
import numpy as np
import pandas as pd
import scipy.cluster.hierarchy as sch
import seaborn as sns
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Ellipse
from pandas import DataFrame
from sklearn.cluster import AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from ...core.base import PlotBase, drawing


class StatisticalStatistics(PlotBase):
    """绘图入口 pca_analysis、pca_loadings、dendrogram_clustering、agglomerative_clustering。数据格式与同名示例一致。"""

    @drawing
    def pca_analysis(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        draw_ellipse: bool = True,
        std: float = 2,
        margin_ratio: float = 0.1,
        dpi: int = 600,
        width_height: tuple = (6, 4.5),
        category: Optional[str] = None,
        colors: Optional[list] = None,
        show_result: bool = True,
        show_legend: bool = True,
        show_figure: bool = True,
        loadings_analysis: bool = False,
        **kwargs,
    ) -> Dict[str, DataFrame]:
        """
        此方法用于绘制 PCA 结果图，输入的 data_dic 的长度需为 1，需要有 category 列
        This method is used to plot PCA results. The length of the input data_dic should be 1 and there should
        be a category column.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: (str) 图片的保存路径
        :param draw_ellipse: (bool) 是否绘制置信椭圆
        :param std: (float) 置信椭圆的标准差范围，默认为 2，此时置信区间为 90%
        :param margin_ratio: (float) 数据距边界的比例，该值需要介于 0 至 1 之间，默认为 0.1
        :param dpi: (int) 图像保存的精度
        :param width_height: (tuple) 图片的宽度和高度，默认为(6, 4.5)
        :param category: (str) 用于分类的列，默认为 self.Category_Index
        :param colors: (str / list) 置信椭圆的填充颜色
        :param show_result: (bool) 是否打印结果，默认为 True。结果为 PCA scores (PCA 得分)
                                   与 Explained variance ratio (方差解释率)
        :param show_legend: (bool) 是否显示图例，默认为 True
        :param show_figure: (bool) 是否显示图片，默认为 True，此项是确保被内部方法调用时不会绘制图像
        :param loadings_analysis: (bool) 是否一同绘制载荷图，使用的参数为默认值，默认为 False
        :param kwargs: Ellipse 方法中的关键字参数

        :return pca_dic: (dict) PCA 分析后的数据 dict ，键为 title，值为 DataFrame 形式的 PCA 结果

        --- **kwargs ---

        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        # 用于分类的列
        if category is None:
            category = self.Category_Index

        # 查看是否给出绘图颜色
        color_palette = self.color_palette if colors is None else colors

        # 关键字参数初始化
        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)

        title, data_df = list(data_dic.items())[0]  # 从 data_dic 中获取标题和数据

        # 提取数据部分和类别标签部分
        category_index = data_df[category]  # 提取名为 Category_Index 的列作为类别标签
        before_pca_df = data_df.drop(columns=[category])  # 剩下的列作为数据部分

        # 获取数据中的唯一类别值
        unique_category = np.unique(category_index)

        # 如果未提供颜色列表，则默认选择 color_palette 中与类别数量匹配的前几个颜色
        if colors is None:
            if len(unique_category) > len(color_palette):
                class_name = self.__class__.__name__  # 获取类名
                method_name = inspect.currentframe().f_code.co_name  # 获取方法名
                raise ValueError(
                    f"\033[95mIn {method_name} of {class_name}\033[0m, "
                    f"There are {len(unique_category)} categories "
                    f"but only {len(color_palette)} colors in the default color palette."
                )
            colors = color_palette[: len(unique_category)]

        # 验证提供的颜色数量是否与类别数量匹配
        elif len(colors) != len(unique_category):
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"There are {len(unique_category)} categories but you provided {len(colors)} colors."
            )

        # 用 0 替换所有缺失值
        before_pca_df = before_pca_df.fillna(0)

        # 标准化处理数据
        x_scaled = StandardScaler().fit_transform(before_pca_df)

        # 使用 PCA 将数据降至 2D
        pca = PCA(n_components=2)
        pca_features = pca.fit_transform(x_scaled)

        # 获取方差解释率（数组形式，长度=2）
        explained_variance_ratio = pca.explained_variance_ratio_

        # 转换 PCA 处理后的结果为 DataFrame，方便后续操作
        pca_df = pd.DataFrame(data=pca_features, columns=["PC1", "PC2"])
        pca_df[category] = category_index

        # 创建绘图对象
        fig, ax = plt.subplots(figsize=width_height, dpi=200, facecolor="w")

        # 验证提供的颜色数量是否与类别数量匹配
        if len(colors) != len(unique_category):
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"the length of the colors list should match the number of categories. "
                f"Currently, the length of the colors list is {len(colors)} "
                f"while the number of categories is {len(unique_category)}."
            )

        palette_dict = dict(zip(unique_category, colors))

        # 使用 seaborn 库的 scatterplot 绘制 PCA 结果
        sns.scatterplot(
            data=pca_df, x="PC1", y="PC2", hue=category, palette=palette_dict, s=40, edgecolor="k", ax=ax
        )

        # 设置刻度限制
        if x_min is not None or x_max is not None:
            plt.xlim((x_min, x_max))
        if y_min is not None or y_max is not None:
            plt.ylim((y_min, y_max))

        # 设置坐标轴字体
        plt.xlabel(xlabel="PC1", fontdict=self.font_title)
        plt.ylabel(ylabel="PC2", fontdict=self.font_title)

        # 设置刻度标签的字体
        plt.xticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        plt.yticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        ax.tick_params(axis="both", which="major", direction="in")

        # 只有当 show_legend 为 True 时才会有图例
        if show_legend:
            plt.legend(prop=self.font_legend)
        else:
            plt.legend().remove()

        # 如果需要绘制置信椭圆
        if draw_ellipse:
            for target, color in zip(unique_category, colors):
                subset = pca_df[pca_df[category] == target]

                # 计算子集的协方差和皮尔逊相关系数
                cov = np.cov(subset.PC1, subset.PC2)
                pearson = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
                ell_radius_x = np.sqrt(1 + pearson)
                ell_radius_y = np.sqrt(1 - pearson)

                # 创建椭圆对象
                ellipse = Ellipse(
                    xy=(0, 0),
                    width=ell_radius_x * 2,
                    height=ell_radius_y * 2,
                    facecolor=color,
                    alpha=0.35,
                    zorder=0,
                    **kwargs,
                )

                # 根据子集的数据分布调整椭圆的大小和位置
                scale_x = np.sqrt(cov[0, 0]) * std
                mean_x = np.mean(subset.PC1)
                scale_y = np.sqrt(cov[1, 1]) * std
                mean_y = np.mean(subset.PC2)

                # 设置椭圆的变换属性
                transform = transforms.Affine2D().rotate_deg(45).scale(scale_x, scale_y).translate(mean_x, mean_y)

                ellipse.set_transform(transform + ax.transData)
                ax.add_patch(ellipse)

        # 在你设置轴范围之前，设置边距
        ax.margins(margin_ratio)

        plt.tight_layout()

        # 如果提供了保存路径，则保存图像到指定路径
        self._save(save_path, title + "_PCA.png", dpi)

        # 显示图像
        self._finish(show_figure)

        if show_result:
            print(f"\033[34mPCA scores\033[0m:\n{pca_df}\n")
            print("\033[32mExplained variance ratio\033[0m:")
            print(f"PC1 explains {explained_variance_ratio[0] * 100:.2f}% of variance")
            print(f"PC2 explains {explained_variance_ratio[1] * 100:.2f}% of variance")
            print()

        # 创建 pca_dic 用于返回 PCA 分析后的数据
        pca_dic = {title: pca_df}
        self.pca_dic = pca_dic

        # 分析载荷图的情况
        if loadings_analysis:
            self.pca_loadings(data_dic=data_dic, category=category, save_path=save_path, dpi=dpi)

        return pca_dic

    @drawing
    def pca_loadings(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        margin_ratio: float = 0.1,
        dpi: int = 600,
        width_height: tuple = (6, 4.5),
        category: Optional[str] = None,
        colors: Optional[list] = None,
        show_result: bool = True,
        show_legend: bool = True,
        **kwargs,
    ) -> Dict[str, DataFrame]:
        """
        此方法用于绘制 PCA 结果图中的载荷图，输入 data_dic 的长度需为 1
        This method is used to plot the load plot in the PCA result plot,
        and the length of the input data_dic must be 1.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: (str) 图片的保存路径
        :param margin_ratio: (float) 数据距边界的比例，该值需要介于 0 至 1 之间，默认为 0.1
        :param dpi: (int) 图像保存的精度
        :param width_height: (tuple) 图片的宽度和高度，默认为(6, 4.5)
        :param category: (str) 用于分类的列，默认为 self.Category_Index
        :param colors: (str / list) 第一个颜色为箭头颜色，第二个颜色为文本颜色，默认为红与黑
        :param show_result: (bool) 是否打印结果，默认为 True。打印内容为 Loadings matrix (载荷矩阵)
        :param show_legend: (bool) 是否显示图例，默认为 True
        :param kwargs: Ellipse 方法中的关键字参数

        :return pca_dic: (dict) PCA 分析后的数据 dict ，键为 title，值为 DataFrame 形式的 PCA 结果

        --- **kwargs ---

        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        # 用于分类的列
        if category is None:
            category = self.Category_Index

        # 查看是否给出绘图颜色
        if colors is not None:
            color_palette = colors
        else:
            color_palette = ["red", "black"]

        # 关键字参数初始化
        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)

        title, data_df = list(data_dic.items())[0]  # 从 data_dic 中获取标题和数据

        # 提取数据部分和类别标签部分
        # category_index = data_df[category]  # 提取名为 Category_Index 的列作为类别标签
        before_pca_df = data_df.drop(columns=[category])  # 剩下的列作为数据部分

        if len(color_palette) < 2:
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"The number of elements in 'colors' must be at least 2."
            )

        # 用 0 替换所有缺失值
        before_pca_df = before_pca_df.fillna(0)

        # 标准化处理数据
        x_scaled = StandardScaler().fit_transform(before_pca_df)

        # 使用 PCA 将数据降至 2D
        pca = PCA(n_components=2)
        pca.fit(x_scaled)  # 执行 PCA

        # 获取变量载荷
        pca_loadings = pca.components_.T

        pc1_loadings = pca_loadings[:, 0]  # 主成分 1 的载荷
        pc2_loadings = pca_loadings[:, 1]  # 主成分 2 的载荷

        # 绘制变量载荷图
        fig, ax = plt.subplots(figsize=width_height, dpi=200, facecolor="w")

        for i, variable in enumerate(before_pca_df.columns):
            plt.arrow(
                0,
                0,
                pc1_loadings[i],
                pc2_loadings[i],
                head_width=0.05,
                head_length=0.05,
                color=color_palette[0],
                alpha=0.8,
            )
            if show_legend:
                plt.text(
                    pc1_loadings[i] * 1.2,
                    pc2_loadings[i] * 1.2,
                    variable,
                    color=color_palette[1],
                    ha="center",
                    va="center",
                    fontfamily=self.font_ticket["family"],
                    fontweight=self.font_ticket["weight"],
                    fontsize=self.font_ticket["size"],
                )

        # 设置刻度限制
        if x_min is not None or x_max is not None:
            plt.xlim((x_min, x_max))
        if y_min is not None or y_max is not None:
            plt.ylim((y_min, y_max))

        # 设置坐标轴字体
        plt.xlabel(xlabel="PC1", fontdict=self.font_title)
        plt.ylabel(ylabel="PC2", fontdict=self.font_title)

        # 设置刻度标签的字体
        plt.xticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        plt.yticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        ax.tick_params(axis="both", which="major", direction="in")

        # 在你设置轴范围之前，设置边距
        ax.margins(margin_ratio)

        plt.tight_layout()

        # 如果提供了保存路径，则保存图像到指定路径
        self._save(save_path, title + "_PCA_loadings.png", dpi)

        # 显示图像
        self._finish()

        if show_result:
            print(f"\033[33mLoadings matrix\033[0m:\n{pca_loadings}")
            print()

        # 创建 pca_dic 用于返回 PCA 分析后的数据
        pca_loadings_dic = {title: pca_loadings}
        self.pca_loadings_dic = pca_loadings_dic

        return pca_loadings_dic

    @drawing
    def dendrogram_clustering(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        method: str = "ward",
        metric: str = "euclidean",
        dpi: int = 600,
        width_height: tuple = (6, 4.5),
        threshold: float = 0.7,
        above_color: Union[str, tuple] = "b",
        p: int = None,
        hide_x: bool = True,
        tree_linewidth: Union[int, float] = 2,
        axes_linewidth: Union[int, float] = 3,
        show_result: bool = True,
        **kwargs,
    ) -> Dict[str, np.ndarray]:
        """
        此方法用于绘制树状聚类分析图，输入的 data_dic 的长度需为 1
        This method is used to draw the tree cluster analysis graph, and the length of the input data_dic should be 1.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame
        :param save_path: (str) 图片的保存路径
        :param method: (str)  参数定义了聚类过程中使用的合并方法，默认为 'ward'。常见的几种方法包括：
                       ['ward', 'single', 'complete', 'average', 'centroid', 'median', 'ward.D', 'ward.D2']
        :param metric: (str) 参数定义了距离度量方式，即在计算样本之间的相似度时使用的度量标准，默认为 'euclidean'。常见的度量方式包括：
                       ['euclidean', 'cityblock', 'cosine', 'minkowski', 'chebyshev', 'hamming', 'jaccard']
        :param dpi: (int) 图像保存的精度
        :param width_height: (tuple) 图片的宽度和高度，默认为(6, 4.5)
        :param threshold: (float) 在 0 至 1 之间，表示上层颜色的值，默认为 0.7
        :param above_color: (str / tuple) 最上方树杈的颜色
        :param p: (int) 横坐标，即叶子节点的个数，默认为 None，表示不限制
        :param hide_x: (bool) 是否隐藏 X 轴刻度，表示样品名，转为为 True
        :param tree_linewidth: (int / float) 树杈的粗线，默认为 2
        :param axes_linewidth: (int / float) 边框的粗线，默认为 3
        :param show_result: (bool) 是否打印结果，默认为 True

        :return tree_dic: (dict) 聚类分析后的数据 dict ，键为 title，值为层次聚类的链接矩阵 (linkage matrix)

        --- **kwargs ---

        - x_label: (str) X 轴的标题
        - y_label: (str) Y 轴的标题
        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值
        - hide_top: (bool) 隐藏上框，默认为 True
        - hide_bottom: (bool) 隐藏下框，默认为 True
        - hide_left: (bool) 隐藏左框，默认为 False
        - hide_right: (bool) 隐藏右框，默认为 True
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        # 关键字参数初始化
        x_label = kwargs.pop("x_label", "")
        y_label = kwargs.pop("y_label", "")
        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)
        hide_top = kwargs.pop("hide_top", True)
        hide_bottom = kwargs.pop("hide_bottom", True)
        hide_left = kwargs.pop("hide_left", False)
        hide_right = kwargs.pop("hide_right", True)

        title, data_df = list(data_dic.items())[0]  # 从 data_dic 中获取标题和数据

        # 检查 data_df 中是否存在 self.Category_Index列
        if self.Category_Index in data_df.columns:
            # 提取数据部分和类别标签部分
            # category_index = data_df[self.Category_Index]  # 提取名为 Category_Index 的列作为类别标签
            data_df = data_df.drop(columns=[self.Category_Index])

        # 用 0 替换所有缺失值
        data_df = data_df.fillna(0)
        # 聚类合并
        z_data = sch.linkage(data_df, method=method, metric=metric)

        # 创建绘图对象
        fig, ax = plt.subplots(figsize=width_height, dpi=200, facecolor="w")

        # 画树状图，使用条件表达式传递 p
        if p is not None:
            sch.dendrogram(
                z_data,
                ax=ax,
                p=p,
                truncate_mode="lastp",
                above_threshold_color=above_color,
                color_threshold=threshold * max(z_data[:, 2]),
                **kwargs,
            )
        else:
            sch.dendrogram(
                z_data,
                ax=ax,
                truncate_mode="lastp",
                above_threshold_color=above_color,
                color_threshold=threshold * max(z_data[:, 2]),
                **kwargs,
            )

        # **修改树状图连线的宽度**
        for line in ax.collections:
            line.set_linewidth(tree_linewidth)  # 这里设置线条宽度

        # 设置刻度限制
        if x_min is not None or x_max is not None:
            plt.xlim((x_min, x_max))
        if y_min is not None or y_max is not None:
            plt.ylim((y_min, y_max))

        # **去除横坐标**
        if hide_x:
            ax.set_xticks([])  # 隐藏 X 轴刻度

        # 加粗纵坐标
        ax.spines["top"].set_linewidth(axes_linewidth)  # 加粗上轴
        ax.spines["bottom"].set_linewidth(axes_linewidth)  # 加粗下轴
        ax.spines["left"].set_linewidth(axes_linewidth)  # 加粗左轴
        ax.spines["right"].set_linewidth(axes_linewidth)  # 加粗右轴
        # 是否隐藏顶部、右侧和底部的边框
        if hide_top:
            ax.spines["top"].set_visible(False)
        if hide_bottom:
            ax.spines["bottom"].set_visible(False)
        if hide_left:
            ax.spines["left"].set_visible(False)
            ax.set_yticks([])  # 隐藏 Y 轴刻度
        if hide_right:
            ax.spines["right"].set_visible(False)

        # 设置坐标轴字体
        plt.xlabel(xlabel=x_label, fontdict=self.font_title)
        plt.ylabel(ylabel=y_label, fontdict=self.font_title)

        # 设置刻度标签的字体
        plt.xticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        plt.yticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        ax.tick_params(axis="both", which="major", direction="in")

        # 在你设置轴范围之前，设置边距
        ax.margins(0.1)

        plt.tight_layout()

        # 如果提供了保存路径，则保存图像到指定路径
        self._save(save_path, title + "_tree.png", dpi)

        # 显示图像
        self._finish()

        if show_result:
            print(z_data)

        # 创建 tree_dic 用于返回聚类分析后的数据
        tree_dic = {title: z_data}
        self.tree_dic = tree_dic

        return tree_dic

    @drawing
    def agglomerative_clustering(
        self,
        data_dic: Optional[dict] = None,
        save_path: Union[bool, str] = True,
        method: str = "ward",
        metric: str = "euclidean",
        dpi: int = 600,
        width_height: tuple = (6, 4.5),
        n_clusters: int = 2,
        colors: list = None,
        point_style: str = "o",
        point_size: float = 3,
        show_result: bool = True,
        **kwargs,
    ) -> Dict[str, np.ndarray]:
        """
        此方法用于二维 (两列数据) 的层次聚类分析图，输入的 data_dic 的长度需为 1
        This method is used for a two-dimensional (two-column data) hierarchical cluster analysis graph, and
        the length of the input data_dic should be 1.

        :param data_dic: (dict) 包含一个键值对，键为 title，值为包含多个指标及类别序号的 DataFrame，数据只会用到前两列
        :param save_path: (str) 图片的保存路径
        :param method: (str)  参数定义了聚类过程中使用的合并方法，默认为 'ward'。常见的几种方法包括：
                       ['ward', 'single', 'complete', 'average', 'centroid', 'median', 'ward.D', 'ward.D2']
        :param metric: (str) 参数定义了距离度量方式，即在计算样本之间的相似度时使用的度量标准，默认为 'euclidean'。常见的度量方式包括：
                       ['euclidean', 'cityblock', 'cosine', 'minkowski', 'chebyshev', 'hamming', 'jaccard']
        :param dpi: (int) 图像保存的精度
        :param width_height: (tuple) 图片的宽度和高度，默认为(6, 4.5)
        :param n_clusters: (int) 将数据分为几类，默认为自动分类，建议手动赋值
        :param colors: (list) 散点颜色，有默认颜色
        :param point_style: (str) 最上方散点的风格，即 scatter 图像散点的风格，默认为点状
        :param point_size: (float) 散点的大小，默认为 3
        :param show_result: (bool) 是否打印结果，默认为 True

        :return z_dic: (dict) 聚类分析后的数据 dict ，键为 title，值为层次聚类的链接矩阵 (linkage matrix)

        --- **kwargs ---

        - x_label: (str) X 轴的标题
        - y_label: (str) Y 轴的标题
        - x_min: (float) X 轴最小值
        - x_max: (float) X 轴最大值
        - y_min: (float) Y 轴最小值
        - y_max: (float) Y 轴最大值
        - hide_top: (bool) 隐藏上框，默认为 False
        - hide_bottom: (bool) 隐藏下框，默认为 False
        - hide_left: (bool) 隐藏左框，默认为 False
        - hide_right: (bool) 隐藏右框，默认为 False
        """

        # 将需要处理的数据赋给 data_dic
        data_dic = self._frames(data_dic)

        save_path = self._directory(save_path)

        # 检查 colors 是否为 None 且长度是否与 n_clusters 一致
        if colors is not None and len(colors) != n_clusters:
            class_name = self.__class__.__name__  # 获取类名
            method_name = inspect.currentframe().f_code.co_name  # 获取方法名
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                f"Length of colors ({len(colors)}) list must match n_clusters ({n_clusters})."
            )

        # 查看是否给出绘图颜色
        if colors is not None:
            color_palette = ListedColormap(colors)
        else:
            color_palette = ListedColormap(self.color_palette)

        # 关键字参数初始化
        x_label = kwargs.pop("x_label", "")
        y_label = kwargs.pop("y_label", "")
        x_min = kwargs.pop("x_min", None)
        x_max = kwargs.pop("x_max", None)
        y_min = kwargs.pop("y_min", None)
        y_max = kwargs.pop("y_max", None)
        hide_top = kwargs.pop("hide_top", False)
        hide_bottom = kwargs.pop("hide_bottom", False)
        hide_left = kwargs.pop("hide_left", False)
        hide_right = kwargs.pop("hide_right", False)

        title, data_df = list(data_dic.items())[0]  # 从 data_dic 中获取标题和数据

        # 检查 data_df 中是否存在 self.Category_Index列
        if self.Category_Index in data_df.columns:
            # 提取数据部分和类别标签部分
            # category_index = data_df[self.Category_Index]  # 提取名为 Category_Index 的列作为类别标签
            data_df = data_df.drop(columns=[self.Category_Index])

        # 用 0 替换所有缺失值
        data_df = data_df.fillna(0)
        # 进行层次聚类
        hc = AgglomerativeClustering(n_clusters=n_clusters, linkage=method, metric=metric)
        # 进行层次聚类，并返回每个样本的聚类标签
        y_hc = hc.fit_predict(data_df)

        # 进行 PCA 绘制时让数据降维 (不会影响聚类结果，只是用于绘图)
        pca_dic = self.pca_analysis(
            data_dic=data_dic, save_path=False, draw_ellipse=False, show_result=False, show_figure=False
        )
        pca_data_df = list(pca_dic.values())[0]  # 从 pca_dic 中获取数据

        # 创建绘图对象
        fig, ax = plt.subplots(figsize=width_height, dpi=200, facecolor="w")

        # 画出聚类结果
        plt.scatter(
            x=pca_data_df.iloc[:, 0],
            y=pca_data_df.iloc[:, 1],
            c=y_hc,
            cmap=color_palette,
            marker=point_style,
            s=point_size,
            **kwargs,
        )

        # 设置刻度限制
        if x_min is not None or x_max is not None:
            plt.xlim((x_min, x_max))
        if y_min is not None or y_max is not None:
            plt.ylim((y_min, y_max))

        # 是否隐藏顶部、右侧和底部的边框
        if hide_top:
            ax.spines["top"].set_visible(False)
        if hide_bottom:
            ax.spines["bottom"].set_visible(False)
        if hide_left:
            ax.spines["left"].set_visible(False)
        if hide_right:
            ax.spines["right"].set_visible(False)

        # 设置坐标轴字体
        plt.xlabel(xlabel=x_label, fontdict=self.font_title)
        plt.ylabel(ylabel=y_label, fontdict=self.font_title)

        # 设置刻度标签的字体
        plt.xticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        plt.yticks(
            fontfamily=self.font_ticket["family"],
            fontweight=self.font_ticket["weight"],
            fontsize=self.font_ticket["size"],
        )
        ax.tick_params(axis="both", which="major", direction="in")

        # 在你设置轴范围之前，设置边距
        ax.margins(0.1)

        plt.tight_layout()

        # 如果提供了保存路径，则保存图像到指定路径
        self._save(save_path, title + "_agglomerative.png", dpi)

        # 显示图像
        self._finish()

        if show_result:
            print(y_hc)

        # 创建 agglomerative_dic 用于返回聚类分析后的数据
        agglomerative_dic = {title: y_hc}
        self.agglomerative_dic = agglomerative_dic

        return agglomerative_dic
