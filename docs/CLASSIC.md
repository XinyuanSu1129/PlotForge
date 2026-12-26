# Plotter 兼容接口与安装

## 统一风格

```python
from plotforge import Plotter, Style, Axis, Canvas, Frame, Type, Legend, Marks, Export

style = Style(
    title="不同温度下的测量值",
    canvas=Canvas(size=(9, 4.8), gradient="mist", angle=90),
    x=Axis(label="温度（°C）", step=100, minor=2),
    y=Axis(label="响应值", limits=(0, 12), decimals=1),
    frame=Frame(direction="in", top=True, right=True, grid_alpha=.25),
    font=Type(label=16, tick=13, note=11),
    legend=Legend(visible=False),
    marks=Marks(xbands=((850, 950),), notes=((900, 9, "峰值"),), arrow="->", offset=(14, 16)),
    export=Export(formats=("png", "pdf"), dpi=300, name="temperature"),
)
p = Plotter(style=style, show=False, save_path="figures")
p.plot_errorbar([700,800,900,1000], [4,7,9,6], yerr=[.3,.4,.2,.5], capsize=4)
print(p.saved_paths)
```

默认采用 Times New Roman 和系统宋体（SimSun、Songti SC 等）。字体缺失会明确报错。直角坐标轴默认四边内向刻度。sage 为浅绿，peach 为暖粉灰紫，mist 为蓝白粉，wheat 为米黄，clay 为杏灰绿。可用颜色元组指定渐变色标或用 None 关闭。热力图、地图等满幅数据图层会保留原始色标。导出透明底时如需移除绘图区渐变，同时设置 gradient=None。

样式优先级为显式 Style 设置、方法设置、图型默认值。面板按各自尺度绘制，共用 Style 轴设置会应用到每个面板。所有方法通过 last_figure 访问成图。默认模式下直接向量绘图方法通常返回 Matplotlib Figure，原有统计和拟合方法保留各自的返回值。常规图示例多为 160 dpi，常规自动保存默认 600 dpi。

## 代码组织

charts/ 按用途分组，catalog/ 负责检索，core/ 管理生命周期与返回值，data/ 转换数据，styles/ 统一样式，annotations/ 处理标注，layouts/ 处理组合，drawing/ 绘制说明图。原有类仍可从顶层导入。修改方法后在源码父目录运行 python3 -m plotforge.catalog.build 刷新索引。

从 Xinyuan Su 的 magiclib 提取的独立科学绘图包，保留通用图表、图形标注和绘图所需的计算。无需安装 magiclib。没有实验项目类、数据库、仪器文件解析、模型训练工作流或 GUI。原代码许可见 LICENSE。

## 开始使用

在 0_Python 目录中可直接导入。如果要在其他目录使用，先在该目录执行以下命令。

```bash
python3 -m pip install ./plotforge
# 如需地图，改用
python3 -m pip install './plotforge[maps]'
```

```python
from plotforge import Plotter

p = Plotter(
    x_list=[0, 1, 2, 3],
    y_list=[1, 4, 2, 5],
    title="sample",
    x_label="Time (s)",
    y_label="Signal",
    save_path="figures",
    show=False,
)
p.plot_line(line_color="#126782", max_show=True, fill_area=True, dpi=300)
print(p.saved_paths)
p.last_figure.savefig("sample.svg", bbox_inches="tight")
```

默认弹窗、未设保存目录时不写文件。构造参数 `show=False` 适合批量出图，图形关闭后仍可用 `last_figure` 取最后一张图。方法的 `save_path=True` 沿用实例目录，`False` 禁止保存，传目录则单独指定。自动创建目录，PNG 默认 600 dpi，重名自动追加 _1、_2。手动调用 Matplotlib 的 savefig 时由调用者管理文件名。可用 english_font、chinese_font 设置本机字体。

## 输入与叠图

```python
import pandas as pd
from plotforge import Plotter

a = pd.DataFrame({"t": [1, 2, 3, 4], "v": [1, 3, 2, 5]})
b = a.assign(v=[2, 2, 4, 3])
p = Plotter(data_dic={"control": a, "sample": b}, show=False)
p.plot_line(
    show_in_one=True, show_label=True, show_grid=True, line_color=["#234760", "#d66845"], save_path="figures"
)
p.plot_scatter(x_marker_range=[2, 3], max_show=True, save_path="figures")
```

单表可写成 `Plotter(data_df=a, title="sample")`。折线、散点默认取前两列，轴标题可另设。范围标注用列表表示闭区间，元组表示开区间。expression 经 SymPy 解析，仅使用自己信任的表达式。图型参数可查 `help(Plotter.plot_line)` 等方法文档。

## 其他图型与原接口

所有方法可从 Plotter 调用，也可以直接导入下表各类。Manager 是 Curves 的别名，Fitter 是 Fitting 的别名。

| 模块与类 | 方法 | 输入和用途 |
| --- | --- | --- |
| curves · Curves | plot_line、plot_scatter | 分图或叠图、坐标翻转、标注、条件选点、极值和渐变背景，折线支持面积填充 |
| curves · Curves | plot_function | 支持 NumPy 数组的函数和 x_range 二元区间 |
| categories · Categories | plot_box、plot_violin、plot_bars、plot_pie | 数值宽表。饼图只传一行，各列为扇区 |
| categories · Categories | plot_scatter_category、plot_scatter_mark_index | 两个数值列和分类列，可指定 x_col、y_col 和标注列 index |
| distributions · Distributions | plot_heatmap、plot_2d_histogram | 数值矩阵、双变量频数 |
| distributions · Distributions | plot_distribution、plot_qq | 单列分布、指定列的正态 Q-Q 图，单列 Q-Q 请设 column_index=0 |
| distributions · Distributions | plot_ridge、plot_jointdistribution | 山脊图前两列为数值和分组，每组至少两个不同值。联合分布用两列数值及分类列 |
| features · Features | get_peak、find_data_peaks、get_plateau | 前两列为 x、y，按阈值或 SciPy 参数标出峰和平台 |
| features · Features | peak_deconvolution | 原曲线与给定峰位、面积参数、高度的高斯分量叠加，沿用原库宽度 area / high |
| multivariate · Statistics | pca_analysis、pca_loadings | 一张表，每行为样本，各数值列为特征，默认分组列 category |
| multivariate · Statistics | dendrogram_clustering、agglomerative_clustering | 单张数值表，层次聚类树与聚类散点 |
| fitting · Fitting | polynomial_fitting、univariate_fitting | 单张 x、y 表，多项式或自定义函数 |
| fitting · Fitting | fitting_functional_after_fetching、fitting_multiple_functional_after_fetching | 数值列名为 x，各行是重复观测，按均值或中位数汇总后绘制单组或多组拟合 |
| fitting · Fitting | fitting_multiple_functional、fitting_multiple_according_model | 每行一条曲线，列名为 x 或指定 x_list。模型可选 polynomial、line、ridge、lasso、elastic、vector、tree、forest |
| metrics · Metrics | plot_confusion、plot_roc_curve | 传入真实标签与预测标签或分数，返回混淆矩阵或各类 AUC。二维分数列按 classes 排列 |
| extras · Extras | get_point_normal、calculate_std、calculate_probability、find_most_color_pixel | 正态样本直方图、概率区间阴影、图片主色块 |
| maps · Maps | plot_map | 地理坐标 GeoTIFF，可叠加 Natural Earth 边界、省界及河流 |

## 分类与拟合示例

```python
import numpy as np
import pandas as pd
from plotforge import Plotter

df = pd.DataFrame({"x": [1, 2, 3, 4, 5, 6], "y": [2, 4, 3, 7, 8, 6], "category": ["A"] * 3 + ["B"] * 3})
p = Plotter(df, show=False, save_path="figures")
p.plot_scatter_category(show_result=False, dpi=150)
p.pca_analysis(show_result=False, dpi=150)
p.plot_ridge(data_dic={"groups": df[["y", "category"]]}, dpi=150)
p.univariate_fitting(function_model=lambda x, a, b: a * x + b, dpi=150)
p.plot_function(function=np.sin, x_range=(0, 2 * np.pi), dpi=150)
p.plot_roc_curve([0, 1, 0, 1], [0.2, 0.8, 0.4, 0.9], dpi=150)
```

## 地图与测试

示例使用合成地形数组。真实地图数据需自行提供。只画栅格时调用 `Plotter().plot_map(map_tif="base.tif", reinforce_rivers=False, lon_range=(90,110), lat_range=(25,35))`，范围须落在底图内。启用矢量图层时传入 map_path，目录结构如下，shp 需配套索引和属性表。

- NaturalEarth/NE1_HR_LC_SR_W_DR.tif（可用 map_tif 替代）
- Rivers/ne_10m_rivers_lake_centerlines.shp（默认开启）
- Boundary/ne_10m_admin_0_countries.shp（show_china_boundary）
- Province/ne_10m_admin_1_states_provinces.shp（show_provinces）

从 0_Python 运行 `python3 -m pytest -q plotforge/tests`。缺少 rasterio 时跳过栅格测试。测试使用非交互 Agg 后端。


## 参考范围

图型覆盖与参数分类参考清华大学出版社的[科研绘图章节目录](https://www.tup.com.cn/booksCenter/bookcatalog?id=11305401)、人民邮电出版社的[Python 数据可视化](https://www.ryjiaoyu.com/book/details/41268)及清华大学出版社的[可视化专著介绍](https://www.tup.com.cn/booksCenter/book_08273001.html)。示例采用合成数据和年度计数示范，地图示例不表示真实地形。
