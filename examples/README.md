# 按数据选择图型

[组合示例](../docs/RECIPES.md) · [模型完整工作流](recipes/model_workflow.py) · [结构化参数协议](../docs/SCHEMA.md) · [自动验图](../docs/QUALITY.md) · [检索与预检](../docs/API.md) · [按名编辑](../docs/EDITING.md) · [毫米排版](../docs/LAYOUT.md) · [照片与纹理](../docs/IMAGING.md)

[三维渲染示例索引](../docs/RENDERING.md#示例索引) · [二维壁画](drawing/mural_2d.py) · [三维壁画](rendering/mural_3d.py) · [无标注版本](images/mural_3d_clean.png)

[图片剪裁与透视](drawing/image.py) · [表面贴图](drawing/surface_image.py) · [说明图、标注与图层示例](../docs/CHARTS.md) · [五维索引](../catalog.json)


Q 表示数值，C 表示分类，T 表示时间。+ 表示最后一个 Q 可重复。编码顺序不影响检索。点击名称看示例，点击预览看图。

变量指观测的属性。多次重复、每组样本数量、编号、误差棒的线宽均不增加变量数。估计值与事先算好的误差作为两列输入时分别计数。横坐标与一批重复响应仍按两个变量计。这里只列适用的数据结构，具体传入宽表、向量还是字典见示例。

## 按参数和数据浏览

[25 个期刊案例 Python 对照表](../docs/JOURNAL_CASES.md)

[期刊图例及数据定义](../docs/JOURNAL.md) · [回归拟合](recipes/regression_fit.py) · [双特征交互](recipes/interaction_surface.py) · [多阶段桑基图](plot_sankey.py) · [双 Y 轴图](plot_dual_axis.py) · [卡通三元图](recipes/ternary_cartoon.py) · [研究区概况](recipes/map_study_area.py)

在 [离线图册](gallery.html) 可按入口和分类筛选。选「pf.plot 方法」找能直接调用的名称，选「示例脚本」找自由绘图、地图或布局代码。输入参数名，展开卡片查看脚本中的关键字。图片、代码和数据均使用相对路径。运行示例时请保留目录结构，重复导出会自动编号。

- [模拟试件强度 CSV](data/strength.csv) 每列是一组独立试件，每组 80 条、单位 MPa。行号不表示配对。比较 [箱线](plot_box.py)、[小提琴](plot_violin.py)、[雨云](plot_raincloud.py)、[条带](plot_strip.py) 和 [山脊](plot_ridge.py) 图。配方 B 混合了两个分布。
- [分组柱图](plot_grouped_bar.py) 输入标准误矩阵，[显著性比较](recipes/significance.py) 从模拟重复测量值计算标准误和独立样本 Welch 检验。图中统计量仅用于演示。
- 自由绘图可从 [探方](drawing/sampling_grid.py)、[地层](drawing/stratigraphy.py)、[反射光路](drawing/reflectance.py) 和 [颗粒分级](drawing/particle_analysis.py) 开始。制样各步骤仍可在 [完整流程](drawing/process.py) 中查看。
- 除标明来源的地图等资料，图册数据和纹理为模拟示例。龟兹地图是本地研究案例，需外置资源；公开包不含本地预览。路径与替代示例见 [地图文档](../docs/MAPS.md)。

## 无观测列

|类型|结构|用途|数据含义|绘图入口|
|---|---|---|---|---|
|-|生成|理论|输入函数或分布设定，无需观测列|[阻尼振荡](plot_function.py) [图](images/plot_function.png)、[区间反推标准差](calculate_std.py) [图](images/calculate_std.png)、[正态区间概率](calculate_probability.py) [图](images/calculate_probability.png)、[正态抽样](get_point_normal.py) [图](images/get_point_normal.png)|
|-|图像|辅助|已有图片或坐标轴|[主色提取](find_most_color_pixel.py) [图](images/find_most_color_pixel.png)、[已有图添加渐变](change_imshow.py) [图](images/change_imshow.png)|

## 单变量

|类型|结构|用途|数据含义|绘图入口|
|---|---|---|---|---|
|Q|样本|分布|一列连续测量|[频数直方](plot_histogram.py) [图](images/plot_histogram.png)、[样本分布](plot_distribution.py) [图](images/plot_distribution.png)、[核密度估计](plot_kde.py) [图](images/plot_kde.png)、[经验累积分布](plot_ecdf.py) [图](images/plot_ecdf.png)、[正态分位比较](plot_qq.py) [图](images/plot_qq.png)、[分组箱线](plot_box.py) [图](images/plot_box.png)、[分组小提琴](plot_violin.py) [图](images/plot_violin.png)|
|Q|样本|方向|一列角度|[方位分布](plot_rose.py) [图](images/plot_rose.png)|
|C|样本|频数|每行一个类别，自动计数|[分类频数](plot_count.py) [图](images/plot_count.png)|

## 双变量

|类型|结构|用途|数据含义|绘图入口|
|---|---|---|---|---|
|CC|配对|频数|同一观测的两个类别，自动交叉计数|[分类列联](plot_contingency.py) [图](images/plot_contingency.png)|
|CC|配对|评价|同一套类别下的真实与预测标签|[分类结果](plot_confusion.py) [图](images/plot_confusion.png)|
|CQ|分组|分布|类别与逐条观测值，每组有多个样本|[分组箱线](plot_box.py) [图](images/plot_box.png)、[分组小提琴](plot_violin.py) [图](images/plot_violin.png)、[组间密度](plot_ridge.py) [图](images/plot_ridge.png)、[雨云分布](plot_raincloud.py) [图](images/plot_raincloud.png)、[分组散点](plot_strip.py) [图](images/plot_strip.png)|
|CQ|汇总|比较|类别与每类的一个汇总值|[系列对比](plot_bars.py) [图](images/plot_bars.png)、[分类排序](plot_lollipop.py) [图](images/plot_lollipop.png)、[帕累托分析](plot_pareto.py) [图](images/plot_pareto.png)|
|CQ|汇总|构成|类别与非负数量|[样本组成](plot_pie.py) [图](images/plot_pie.png)、[样本构成](plot_donut.py) [图](images/plot_donut.png)、[逐级筛选](plot_funnel.py) [图](images/plot_funnel.png)|
|CQ|有序|变化|有序阶段与增减量|[阶段增减](plot_waterfall.py) [图](images/plot_waterfall.png)|
|CQ|配对|评价|二分类真实标签与正类得分|[受试者工作特征](plot_roc_curve.py) [图](images/plot_roc_curve.png)、[精确率与召回率](plot_precision_recall.py) [图](images/plot_precision_recall.png)|
|QQ+|矩阵|解释|特征值与同形贡献矩阵|[SHAP 特征重要性总览图](plot_shap_summary.py) [图](images/plot_shap_summary.png)|
|QQ+|矩阵|交互|非负对称强度矩阵或逐样本对称交互张量|[交互作用强度气泡图](plot_interaction_matrix.py) [图](images/plot_interaction_matrix.png)|
|QQ|样本|解释|特征与贡献等长，可按另一特征着色|[单特征依赖图](plot_dependence.py) [图](images/plot_dependence.png)|
|QQ+|矩阵|交集|每行一个对象，每列一个集合，取值 0 或 1|[UpSet 集合交集图](plot_upset.py) [图](images/plot_upset.png)|
|QQ|样本|差异|有符号效应量与 (0,1] 概率等长|[差异分析火山图](plot_volcano.py) [图](images/plot_volcano.png)|
|QQ+|矩阵|比较|每行一圈，每列一个扇区|[极坐标热图](plot_polar_heatmap.py) [图](images/plot_polar_heatmap.png)|
|QQ+|矩阵|关系|对称邻接矩阵，正负权重分色|[节点链接网络图](plot_network.py) [图](images/plot_network.png)|
|QQ|样本|关系|同一观测的两个连续指标|[观测散点](plot_scatter.py) [图](images/plot_scatter.png)、[二维频数](plot_2d_histogram.py) [图](images/plot_2d_histogram.png)、[六边形分箱](plot_hexbin.py) [图](images/plot_hexbin.png)、[二维核密度](plot_density2d.py) [图](images/plot_density2d.png)、[线性回归与置信带](plot_regression.py) [图](images/plot_regression.png)|
|QQ|样本|拟合|数值自变量与响应值|[二次拟合](polynomial_fitting.py) [图](images/polynomial_fitting.png)、[指数衰减拟合](univariate_fitting.py) [图](images/univariate_fitting.png)|
|QQ|配对|一致性|两种方法对同一样本的测量结果|[配对一致性](plot_bland_altman.py) [图](images/plot_bland_altman.png)|
|QQ|配对|评价|实测值与预测值|[预测残差](plot_residuals.py) [图](images/plot_residuals.png)|
|QQ|有序|趋势|数值坐标与响应值，按横轴顺序排列|[偏差面积](plot_area.py) [图](images/plot_area.png)、[年度变化](plot_line.py) [图](images/plot_line.png)、[阶梯响应](plot_step.py) [图](images/plot_step.png)、[离散采样](plot_stem.py) [图](images/plot_stem.png)、[滚动统计](plot_rolling.py) [图](images/plot_rolling.png)、[局部放大](plot_inset.py) [图](images/plot_inset.png)|
|QQ|有序|特征|有序横坐标与信号强度|[上升段峰值](get_peak.py) [图](images/get_peak.png)、[显著峰位](find_data_peaks.py) [图](images/find_data_peaks.png)、[稳定区间](get_plateau.py) [图](images/get_plateau.png)、[双峰分量](peak_deconvolution.py) [图](images/peak_deconvolution.png)|
|TQ|有序|趋势|日期时间与一个数值指标|[偏差面积](plot_area.py) [图](images/plot_area.png)、[年度变化](plot_line.py) [图](images/plot_line.png)、[阶梯响应](plot_step.py) [图](images/plot_step.png)、[滚动统计](plot_rolling.py) [图](images/plot_rolling.png)、[观测散点](plot_scatter.py) [图](images/plot_scatter.png)|
|QQ|重复|不确定性|横坐标与重复测量的同一响应量|[重复观测均值与 95% 置信区间](plot_mean_ci.py) [图](images/plot_mean_ci.png)、[均值拟合](fitting_functional_after_fetching.py) [图](images/fitting_functional_after_fetching.png)|
|QQ+|矩阵|相关|每行一个样本，每列一个数值指标|[相关矩阵](plot_correlation.py) [图](images/plot_correlation.png)、[测量矩阵](plot_heatmap.py) [图](images/plot_heatmap.png)|
|QQ+|矩阵|聚类|数值特征矩阵|[层次聚类树](dendrogram_clustering.py) [图](images/dendrogram_clustering.png)、[凝聚聚类](agglomerative_clustering.py) [图](images/agglomerative_clustering.png)|

## 三变量

|类型|结构|用途|数据含义|绘图入口|
|---|---|---|---|---|
|QQQ|区间|不确定性|横坐标、估计值和对称误差|[年度测量与误差](plot_errorbar.py) [图](images/plot_errorbar.png)|
|TQQ|区间|不确定性|时间、估计值和对称误差|[年度测量与误差](plot_errorbar.py) [图](images/plot_errorbar.png)|
|CQQ|区间|进度|阶段与数值起止位置|[阶段进度](plot_timeline.py) [图](images/plot_timeline.png)|
|CQQ|分组|差异|区段、非负位置、概率等长|[曼哈顿图](plot_manhattan.py) [图](images/plot_manhattan.png)|
|CQQ|配对|比较|类别与成对数值|[两期斜率](plot_slope.py) [图](images/plot_slope.png)、[配对比较](plot_dumbbell.py) [图](images/plot_dumbbell.png)|
|CQQ|分组|关系|分组标签与两个连续指标|[分类散点](plot_scatter_category.py) [图](images/plot_scatter_category.png)、[样本编号](plot_scatter_mark_index.py) [图](images/plot_scatter_mark_index.png)、[联合分布](plot_jointdistribution.py) [图](images/plot_jointdistribution.png)|
|CCQ、CCCQ|汇总|构成|起点、可选中间阶段、终点与正流量等长|[多阶段桑基图](plot_sankey.py) [图](images/plot_sankey.png)|
|CCQ|汇总|构成|父类、子项和正值等长|[嵌套圆形图](plot_nested_circles.py) [图](images/plot_nested_circles.png)|
|CCQ|汇总|比较|两类交叉维度与一个汇总量|[分组柱形](plot_grouped_bar.py) [图](images/plot_grouped_bar.png)、[堆叠柱形](plot_stacked_bar.py) [图](images/plot_stacked_bar.png)、[系列对比](plot_bars.py) [图](images/plot_bars.png)、[五个时段的研究方向](plot_bubble_matrix.py) [图](images/plot_bubble_matrix.png)、[测量矩阵](plot_heatmap.py) [图](images/plot_heatmap.png)|
|CTQ|汇总|比较|类别、时间与指标值|[五个时段的研究方向](plot_bubble_matrix.py) [图](images/plot_bubble_matrix.png)、[分组柱形](plot_grouped_bar.py) [图](images/plot_grouped_bar.png)、[堆叠柱形](plot_stacked_bar.py) [图](images/plot_stacked_bar.png)、[分组面积](plot_stackarea.py) [图](images/plot_stackarea.png)、[四组测量](plot_panels.py) [图](images/plot_panels.png)|
|CQQ|重复|拟合|组别、横坐标和重复响应|[分组均值拟合](fitting_multiple_functional_after_fetching.py) [图](images/fitting_multiple_functional_after_fetching.png)|
|CQQ|有序|拟合|组别、横坐标与响应|[多系列直线拟合](fitting_multiple_functional.py) [图](images/fitting_multiple_functional.png)、[多系列回归](fitting_multiple_according_model.py) [图](images/fitting_multiple_according_model.png)|
|QQQ|样本|关系|两个坐标与第三指标|[多变量气泡](plot_bubble.py) [图](images/plot_bubble.png)、[三维散点](plot_scatter3d.py) [图](images/plot_scatter3d.png)|
|QQQ|组成|构成|同一整体的三个非负组分|[三元组成](plot_ternary.py) [图](images/plot_ternary.png)|
|QQQ|有序|轨迹|按观测顺序排列的三个空间坐标|[螺旋轨迹](plot_trajectory3d.py) [图](images/plot_trajectory3d.png)|
|QQQ|网格|标量场|坐标 x、y 与高度 z|[三维曲面](plot_surface.py) [图](images/plot_surface.png)、[标量场等值线](plot_contour.py) [图](images/plot_contour.png)、[三维网格](plot_wireframe.py) [图](images/plot_wireframe.png)|
|QQQ|有序|趋势|共用横轴的两个测量量|[数量与比率](plot_dual_axis.py) [图](images/plot_dual_axis.png)|
|TQQ|有序|趋势|时间与两个测量量|[数量与比率](plot_dual_axis.py) [图](images/plot_dual_axis.png)|
|QQQ+|有序|趋势|共同横坐标与多个响应量|[四组测量](plot_panels.py) [图](images/plot_panels.png)、[分组面积](plot_stackarea.py) [图](images/plot_stackarea.png)|
|TQQ+|有序|趋势|时间与多个响应量|[四组测量](plot_panels.py) [图](images/plot_panels.png)、[分组面积](plot_stackarea.py) [图](images/plot_stackarea.png)|
|CQQ+|矩阵|降维|分组标签与至少两个数值特征|[主成分得分](pca_analysis.py) [图](images/pca_analysis.png)、[主成分载荷](pca_loadings.py) [图](images/pca_loadings.png)|
|CQQ+|汇总|比较|每个类别的多个数值指标|[分组柱形](plot_grouped_bar.py) [图](images/plot_grouped_bar.png)、[堆叠柱形](plot_stacked_bar.py) [图](images/plot_stacked_bar.png)|
|QQQ|空间|地图|经度、纬度与栅格值|[合成地形](plot_map.py) [图](images/plot_map.png)|

## 四变量及以上

|类型|结构|用途|数据含义|绘图入口|
|---|---|---|---|---|
|QQQQ|区间|不确定性|横坐标、估计值、下界和上界|[测量上下界](plot_band.py) [图](images/plot_band.png)|
|TQQQ|区间|不确定性|时间、估计值、下界和上界|[测量上下界](plot_band.py) [图](images/plot_band.png)|
|CQQQ|区间|不确定性|类别、估计值和两端界限|[估计值与区间](plot_forest.py) [图](images/plot_forest.png)|
|QQQQ|样本|关系|横纵坐标、面积变量与颜色变量|[多变量气泡](plot_bubble.py) [图](images/plot_bubble.png)、[三维散点](plot_scatter3d.py) [图](images/plot_scatter3d.png)|
|QQQQ|网格|向量场|坐标 x、y 与向量分量 u、v|[矢量场](plot_quiver.py) [图](images/plot_quiver.png)、[流线场](plot_stream.py) [图](images/plot_stream.png)|
|CQQQ+|矩阵|比较|组别与至少三项同量纲指标|[多指标比较](plot_radar.py) [图](images/plot_radar.png)|

## 按模块浏览

### 序列与版式

- [年度测量与误差 · plot_errorbar](plot_errorbar.py) ｜ [样图](images/plot_errorbar.png)
- [测量上下界 · plot_band](plot_band.py) ｜ [样图](images/plot_band.png)
- [重复观测均值与 95% 置信区间 · plot_mean_ci](plot_mean_ci.py) ｜ [样图](images/plot_mean_ci.png)
- [阶梯响应 · plot_step](plot_step.py) ｜ [样图](images/plot_step.png)
- [离散采样 · plot_stem](plot_stem.py) ｜ [样图](images/plot_stem.png)
- [分组面积 · plot_stackarea](plot_stackarea.py) ｜ [样图](images/plot_stackarea.png)
- [滚动统计 · plot_rolling](plot_rolling.py) ｜ [样图](images/plot_rolling.png)
- [数量与比率 · plot_dual_axis](plot_dual_axis.py) ｜ [样图](images/plot_dual_axis.png)
- [四组测量 · plot_panels](plot_panels.py) ｜ [样图](images/plot_panels.png)
- [局部放大 · plot_inset](plot_inset.py) ｜ [样图](images/plot_inset.png)

### 分类比较与构成

- [分组柱形 · plot_grouped_bar](plot_grouped_bar.py) ｜ [样图](images/plot_grouped_bar.png)
- [堆叠柱形 · plot_stacked_bar](plot_stacked_bar.py) ｜ [样图](images/plot_stacked_bar.png)
- [分类排序 · plot_lollipop](plot_lollipop.py) ｜ [样图](images/plot_lollipop.png)
- [配对比较 · plot_dumbbell](plot_dumbbell.py) ｜ [样图](images/plot_dumbbell.png)
- [阶段增减 · plot_waterfall](plot_waterfall.py) ｜ [样图](images/plot_waterfall.png)
- [样本构成 · plot_donut](plot_donut.py) ｜ [样图](images/plot_donut.png)
- [逐级筛选 · plot_funnel](plot_funnel.py) ｜ [样图](images/plot_funnel.png)
- [多变量气泡 · plot_bubble](plot_bubble.py) ｜ [样图](images/plot_bubble.png)
- [五个时段的研究方向 · plot_bubble_matrix](plot_bubble_matrix.py) ｜ [样图](images/plot_bubble_matrix.png)
- [阶段进度 · plot_timeline](plot_timeline.py) ｜ [样图](images/plot_timeline.png)
- [分类频数 · plot_count](plot_count.py) ｜ [样图](images/plot_count.png)
- [分类列联 · plot_contingency](plot_contingency.py) ｜ [样图](images/plot_contingency.png)

### 空间场与多维坐标

- [标量场等值线 · plot_contour](plot_contour.py) ｜ [样图](images/plot_contour.png)
- [三维曲面 · plot_surface](plot_surface.py) ｜ [样图](images/plot_surface.png)
- [三维网格 · plot_wireframe](plot_wireframe.py) ｜ [样图](images/plot_wireframe.png)
- [矢量场 · plot_quiver](plot_quiver.py) ｜ [样图](images/plot_quiver.png)
- [流线场 · plot_stream](plot_stream.py) ｜ [样图](images/plot_stream.png)
- [多指标比较 · plot_radar](plot_radar.py) ｜ [样图](images/plot_radar.png)
- [方位分布 · plot_rose](plot_rose.py) ｜ [样图](images/plot_rose.png)
- [三维散点 · plot_scatter3d](plot_scatter3d.py) ｜ [样图](images/plot_scatter3d.png)
- [螺旋轨迹 · plot_trajectory3d](plot_trajectory3d.py) ｜ [样图](images/plot_trajectory3d.png)
- [三元组成 · plot_ternary](plot_ternary.py) ｜ [样图](images/plot_ternary.png)

### 分布、区间与统计诊断

- [频数直方 · plot_histogram](plot_histogram.py) ｜ [样图](images/plot_histogram.png)
- [经验累积分布 · plot_ecdf](plot_ecdf.py) ｜ [样图](images/plot_ecdf.png)
- [核密度估计 · plot_kde](plot_kde.py) ｜ [样图](images/plot_kde.png)
- [六边形分箱 · plot_hexbin](plot_hexbin.py) ｜ [样图](images/plot_hexbin.png)
- [二维核密度 · plot_density2d](plot_density2d.py) ｜ [样图](images/plot_density2d.png)
- [线性回归与置信带 · plot_regression](plot_regression.py) ｜ [样图](images/plot_regression.png)
- [相关矩阵 · plot_correlation](plot_correlation.py) ｜ [样图](images/plot_correlation.png)
- [分组散点 · plot_strip](plot_strip.py) ｜ [样图](images/plot_strip.png)
- [雨云分布 · plot_raincloud](plot_raincloud.py) ｜ [样图](images/plot_raincloud.png)
- [估计值与区间 · plot_forest](plot_forest.py) ｜ [样图](images/plot_forest.png)
- [配对一致性 · plot_bland_altman](plot_bland_altman.py) ｜ [样图](images/plot_bland_altman.png)
- [预测残差 · plot_residuals](plot_residuals.py) ｜ [样图](images/plot_residuals.png)
- [精确率与召回率 · plot_precision_recall](plot_precision_recall.py) ｜ [样图](images/plot_precision_recall.png)
- [帕累托分析 · plot_pareto](plot_pareto.py) ｜ [样图](images/plot_pareto.png)

### 曲线与散点

- [年度变化 · plot_line](plot_line.py) ｜ [样图](images/plot_line.png)
- [观测散点 · plot_scatter](plot_scatter.py) ｜ [样图](images/plot_scatter.png)
- [阻尼振荡 · plot_function](plot_function.py) ｜ [样图](images/plot_function.png)

### 分组统计

- [分组箱线 · plot_box](plot_box.py) ｜ [样图](images/plot_box.png)
- [分组小提琴 · plot_violin](plot_violin.py) ｜ [样图](images/plot_violin.png)
- [系列对比 · plot_bars](plot_bars.py) ｜ [样图](images/plot_bars.png)
- [样本组成 · plot_pie](plot_pie.py) ｜ [样图](images/plot_pie.png)
- [分类散点 · plot_scatter_category](plot_scatter_category.py) ｜ [样图](images/plot_scatter_category.png)
- [样本编号 · plot_scatter_mark_index](plot_scatter_mark_index.py) ｜ [样图](images/plot_scatter_mark_index.png)

### 分布图与矩阵

- [二维频数 · plot_2d_histogram](plot_2d_histogram.py) ｜ [样图](images/plot_2d_histogram.png)
- [正态分位比较 · plot_qq](plot_qq.py) ｜ [样图](images/plot_qq.png)
- [测量矩阵 · plot_heatmap](plot_heatmap.py) ｜ [样图](images/plot_heatmap.png)
- [组间密度 · plot_ridge](plot_ridge.py) ｜ [样图](images/plot_ridge.png)
- [样本分布 · plot_distribution](plot_distribution.py) ｜ [样图](images/plot_distribution.png)
- [联合分布 · plot_jointdistribution](plot_jointdistribution.py) ｜ [样图](images/plot_jointdistribution.png)

### 降维与聚类

- [主成分得分 · pca_analysis](pca_analysis.py) ｜ [样图](images/pca_analysis.png)
- [主成分载荷 · pca_loadings](pca_loadings.py) ｜ [样图](images/pca_loadings.png)
- [层次聚类树 · dendrogram_clustering](dendrogram_clustering.py) ｜ [样图](images/dendrogram_clustering.png)
- [凝聚聚类 · agglomerative_clustering](agglomerative_clustering.py) ｜ [样图](images/agglomerative_clustering.png)

### 峰值与平台

- [双峰分量 · peak_deconvolution](peak_deconvolution.py) ｜ [样图](images/peak_deconvolution.png)
- [上升段峰值 · get_peak](get_peak.py) ｜ [样图](images/get_peak.png)
- [显著峰位 · find_data_peaks](find_data_peaks.py) ｜ [样图](images/find_data_peaks.png)
- [稳定区间 · get_plateau](get_plateau.py) ｜ [样图](images/get_plateau.png)

### 地图

- [合成地形 · plot_map](plot_map.py) ｜ [样图](images/plot_map.png)

### 分类评价

- [分类结果 · plot_confusion](plot_confusion.py) ｜ [样图](images/plot_confusion.png)
- [受试者工作特征 · plot_roc_curve](plot_roc_curve.py) ｜ [样图](images/plot_roc_curve.png)

### 正态分布与颜色

- [正态抽样 · get_point_normal](get_point_normal.py) ｜ [样图](images/get_point_normal.png)
- [区间反推标准差 · calculate_std](calculate_std.py) ｜ [样图](images/calculate_std.png)
- [正态区间概率 · calculate_probability](calculate_probability.py) ｜ [样图](images/calculate_probability.png)
- [主色提取 · find_most_color_pixel](find_most_color_pixel.py) ｜ [样图](images/find_most_color_pixel.png)

### 拟合

- [二次拟合 · polynomial_fitting](polynomial_fitting.py) ｜ [样图](images/polynomial_fitting.png)
- [指数衰减拟合 · univariate_fitting](univariate_fitting.py) ｜ [样图](images/univariate_fitting.png)
- [均值拟合 · fitting_functional_after_fetching](fitting_functional_after_fetching.py) ｜ [样图](images/fitting_functional_after_fetching.png)
- [分组均值拟合 · fitting_multiple_functional_after_fetching](fitting_multiple_functional_after_fetching.py) ｜ [样图](images/fitting_multiple_functional_after_fetching.png)
- [多系列直线拟合 · fitting_multiple_functional](fitting_multiple_functional.py) ｜ [样图](images/fitting_multiple_functional.png)
- [多系列回归 · fitting_multiple_according_model](fitting_multiple_according_model.py) ｜ [样图](images/fitting_multiple_according_model.png)

### 辅助工具

- [已有图添加渐变 · change_imshow](change_imshow.py) ｜ [样图](images/change_imshow.png)


### 趋势与比较扩展

- [偏差面积](plot_area.py)
- [两期斜率](plot_slope.py)

<!-- BEGIN ADVANCED EXAMPLES -->
## 科研专项扩展示例

|类型|示例|预览|
|---|---|---|
|统计|[泰勒图 · plot_taylor](plot_taylor.py)|[PNG](images/plot_taylor.png)|
|统计|[概率校准曲线 · plot_calibration](plot_calibration.py)|[PNG](images/plot_calibration.png)|
|统计|[自相关函数图 · plot_acf](plot_acf.py)|[PNG](images/plot_acf.png)|
|统计|[Kaplan–Meier 生存曲线 · plot_kaplan_meier](plot_kaplan_meier.py)|[PNG](images/plot_kaplan_meier.png)|
|统计|[回归影响诊断图 · plot_influence](plot_influence.py)|[PNG](images/plot_influence.png)|
|统计|[显著性分区漏斗图 · plot_contour_funnel](plot_contour_funnel.py)|[PNG](images/plot_contour_funnel.png)|
|统计|[函数型箱线图 · plot_functional_boxplot](plot_functional_boxplot.py)|[PNG](images/plot_functional_boxplot.png)|
|统计|[列联表马赛克图 · plot_mosaic](plot_mosaic.py)|[PNG](images/plot_mosaic.png)|
|统计|[单样本 SHAP 贡献瀑布图 · plot_shap_waterfall](plot_shap_waterfall.py)|[PNG](images/plot_shap_waterfall.png)|
|统计|[DET 检测错误权衡曲线 · plot_det](plot_det.py)|[PNG](images/plot_det.png)|
|空间|[遗址分区采样的欧氏 Voronoi 图 · plot_voronoi](plot_voronoi.py)|[PNG](images/plot_voronoi.png)|
|空间|[风速等级风玫瑰图 · plot_windrose_speed](plot_windrose_speed.py)|[PNG](images/plot_windrose_speed.png)|
|空间|[风羽场 · plot_wind_barbs](plot_wind_barbs.py)|[PNG](images/plot_wind_barbs.png)|
|空间|[气象站填图 · plot_weather_stations](plot_weather_stations.py)|[PNG](images/plot_weather_stations.png)|
|三维数据图|[多孔材料三维体素（示意掩码，不是显微 CT 实测或形貌重建） · plot_voxels](plot_voxels.py)|[PNG](images/plot_voxels.png)|
|三维数据图|[不规则采样三角曲面 · plot_trisurface](plot_trisurface.py)|[PNG](images/plot_trisurface.png)|
|专项分析|[颜料 xy 色度位置比较（合成示例），底图取自 CIE 标准色度轨迹 · plot_chromaticity](plot_chromaticity.py)|[PNG](images/plot_chromaticity.png)|
|专项分析|[Harris 地层关系：年轻地层在上、早期地层在下 · plot_harris](plot_harris.py)|[PNG](images/plot_harris.png)|
|专项分析|[同一单位下，矿源参照和模拟样品的元素相对浓度曲线 · plot_geochemical_spider](plot_geochemical_spider.py)|[PNG](images/plot_geochemical_spider.png)|
|专项分析|[TAS 风格通用分区图 · plot_classification](plot_classification.py)|[PNG](images/plot_classification.png)|
|专项分析|[下半球等面积极点密度，演示模拟构造面产状的双峰方向 · plot_stereonet](plot_stereonet.py)|[PNG](images/plot_stereonet.png)|
|专项分析|[外部定义晶向色键渲染示例：演示三角网与逐面颜色输入，非标准晶体 IPF 色键 · plot_ipf_key](plot_ipf_key.py)|[PNG](images/plot_ipf_key.png)|
|专项分析|[岩盐型理想结构示意：显式晶胞基矢、分数坐标与球面半径，非实测结构参数 · plot_crystal_cell](plot_crystal_cell.py)|[PNG](images/plot_crystal_cell.png)|
|专项分析|[外部网格可视化：基底上的模拟八边形晶体，不作 Wulff 平衡形貌计算 · plot_crystal_morphology](plot_crystal_morphology.py)|[PNG](images/plot_crystal_morphology.png)|
|专项分析|[阻抗谱 Nyquist 示例：合成 RC 响应和理想参考曲线，明确 -Im(Z) 轴 · plot_nyquist](plot_nyquist.py)|[PNG](images/plot_nyquist.png)|
|说明图|[命名锚点与随动连接：移动节点后连接自动更新 · anchor_connections](drawing/anchor_connections.py)|[PNG](images/anchor_connections.png)|
|说明图|[半径与直径标注 · radial_dimensions](drawing/radial_dimensions.py)|[PNG](images/radial_dimensions.png)|
|说明图|[薄凸透镜两条近轴主光线，给定参数精确按薄透镜公式求像 · thin_lens](drawing/thin_lens.py)|[PNG](images/thin_lens.png)|
|说明图|[自动DAG分层与节点分组 · dag_layout](drawing/dag_layout.py)|[PNG](images/dag_layout.png)|
|说明图|[合成数字时序：时钟、使能、总线、未知/高阻状态 · digital_timing](drawing/digital_timing.py)|[PNG](images/digital_timing.png)|
|说明图|[RC低通测量概念电路：符号及命名端口，非电路仿真 · analog_circuit](drawing/analog_circuit.py)|[PNG](images/analog_circuit.png)|
|说明图|[AND、NOT、OR 组合信号示意 · logic_gates](drawing/logic_gates.py)|[PNG](images/logic_gates.png)|
<!-- END ADVANCED EXAMPLES -->

轻量叠图：[曲线与插图](recipes/lightweight_overlays.py)、[图像与标注](recipes/overlay_image_marks.py)、[逐边样式](recipes/network_edge_styles.py)。

字体与化学式混排：[font_typography](recipes/font_typography.py)。
