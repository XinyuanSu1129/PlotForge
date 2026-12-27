# 数据方法速查
按变量和目的定位。点击方法进入可运行示例，点击分类查看源码。通用参数与默认值见[手册](../PARAMETERS.md)。
|图型和方法|变量|结构与用途|几何|能力|分类|
|---|---|---|---|---|---|
|[曼哈顿图 plot_manhattan](../examples/plot_manhattan.py)|CQQ|分组 / 差异|点|标注|[统计](../charts/statistical/metrics.py)|
|[极坐标热图 plot_polar_heatmap](../examples/plot_polar_heatmap.py)|QQ+|矩阵 / 比较|面、矩阵|色彩映射、标注|[矩阵](../charts/matrix/comparison.py)|
|[嵌套圆形图 plot_nested_circles](../examples/plot_nested_circles.py)|CCQ|汇总 / 构成|面|标注|[构成](../charts/composition/circles.py)|
|[节点链接网络图 plot_network](../examples/plot_network.py)|QQ+|矩阵 / 关系|点、线、矩阵|标注|[关系](../charts/relationship/networks.py)|
|[单特征依赖图 plot_dependence](../examples/plot_dependence.py)|QQQ、QQ|样本 / 解释|点|色彩映射、标注|[关系](../charts/relationship/inference.py)|
|[差异分析火山图 plot_volcano](../examples/plot_volcano.py)|QQ|样本 / 差异|点|标注|[统计](../charts/statistical/metrics.py)|
|[UpSet 集合交集图 plot_upset](../examples/plot_upset.py)|QQ+|矩阵 / 交集|点、柱、矩阵|标注|[矩阵](../charts/matrix/comparison.py)|
|[多阶段桑基图 plot_sankey](../examples/plot_sankey.py)|CCQ、CCCQ|汇总 / 构成|面|标注|[构成](../charts/composition/comparison.py)|
|[交互作用强度气泡图 plot_interaction_matrix](../examples/plot_interaction_matrix.py)|QQ+|矩阵 / 交互|点、矩阵|色彩映射、标注|[矩阵](../charts/matrix/inference.py)|
|[SHAP 特征重要性总览图 plot_shap_summary](../examples/plot_shap_summary.py)|QQ+|矩阵 / 解释|点、矩阵|色彩映射、标注|[矩阵](../charts/matrix/inference.py)|
|[频数直方 plot_histogram](../examples/plot_histogram.py)|Q|样本 / 分布|柱|标注|[分布](../charts/distribution/inference.py)|
|[样本分布 plot_distribution](../examples/plot_distribution.py)|Q|样本 / 分布|线、面|标注|[分布](../charts/distribution/distributions.py)|
|[核密度估计 plot_kde](../examples/plot_kde.py)|Q|样本 / 分布|线、面|标注|[分布](../charts/distribution/inference.py)|
|[经验累积分布 plot_ecdf](../examples/plot_ecdf.py)|Q|样本 / 分布|线|标注|[分布](../charts/distribution/inference.py)|
|[正态分位比较 plot_qq](../examples/plot_qq.py)|Q|样本 / 分布|点|标注|[分布](../charts/distribution/distributions.py)|
|[分组箱线 plot_box](../examples/plot_box.py)|Q、CQ|样本 / 分布、分组 / 分布|区间|标注|[分布](../charts/distribution/categories.py)|
|[分组小提琴 plot_violin](../examples/plot_violin.py)|Q、CQ|样本 / 分布、分组 / 分布|面、区间|标注|[分布](../charts/distribution/categories.py)|
|[方位分布 plot_rose](../examples/plot_rose.py)|Q|样本 / 方向|面、柱|标注|[分布](../charts/distribution/fields.py)|
|[分类频数 plot_count](../examples/plot_count.py)|C|样本 / 频数|柱|标注|[比较](../charts/comparison/comparison.py)|
|[分类列联 plot_contingency](../examples/plot_contingency.py)|CC|配对 / 频数|矩阵|标注|[矩阵](../charts/matrix/comparison.py)|
|[分类结果 plot_confusion](../examples/plot_confusion.py)|CC|配对 / 评价|矩阵|标注|[矩阵](../charts/matrix/metrics.py)|
|[组间密度 plot_ridge](../examples/plot_ridge.py)|CQ|分组 / 分布|线、面|标注|[分布](../charts/distribution/distributions.py)|
|[雨云分布 plot_raincloud](../examples/plot_raincloud.py)|CQ|分组 / 分布|面、区间|标注|[分布](../charts/distribution/inference.py)|
|[分组散点 plot_strip](../examples/plot_strip.py)|CQ|分组 / 分布|点|标注|[分布](../charts/distribution/inference.py)|
|[系列对比 plot_bars](../examples/plot_bars.py)|CQ、CCQ|汇总 / 比较|柱|标注|[比较](../charts/comparison/categories.py)|
|[分类排序 plot_lollipop](../examples/plot_lollipop.py)|CQ|汇总 / 比较|区间|标注|[比较](../charts/comparison/comparison.py)|
|[帕累托分析 plot_pareto](../examples/plot_pareto.py)|CQ|汇总 / 比较|柱|双轴、标注|[比较](../charts/comparison/inference.py)|
|[样本组成 plot_pie](../examples/plot_pie.py)|CQ|汇总 / 构成|面|标注|[构成](../charts/composition/categories.py)|
|[样本构成 plot_donut](../examples/plot_donut.py)|CQ|汇总 / 构成|面|标注|[构成](../charts/composition/comparison.py)|
|[逐级筛选 plot_funnel](../examples/plot_funnel.py)|CQ|汇总 / 构成|面|标注|[构成](../charts/composition/comparison.py)|
|[阶段增减 plot_waterfall](../examples/plot_waterfall.py)|CQ|有序 / 变化|柱|标注|[比较](../charts/comparison/comparison.py)|
|[受试者工作特征 plot_roc_curve](../examples/plot_roc_curve.py)|CQ|配对 / 评价|线|标注|[统计](../charts/statistical/metrics.py)|
|[精确率与召回率 plot_precision_recall](../examples/plot_precision_recall.py)|CQ|配对 / 评价|线|标注|[统计](../charts/statistical/inference.py)|
|[观测散点 plot_scatter](../examples/plot_scatter.py)|QQ、TQ|样本 / 关系、有序 / 趋势|点|峰值标注、标注|[关系](../charts/relationship/scatter.py)|
|[二维频数 plot_2d_histogram](../examples/plot_2d_histogram.py)|QQ|样本 / 关系|矩阵|标注|[关系](../charts/relationship/distributions.py)|
|[六边形分箱 plot_hexbin](../examples/plot_hexbin.py)|QQ|样本 / 关系|面|色彩映射、标注|[关系](../charts/relationship/inference.py)|
|[二维核密度 plot_density2d](../examples/plot_density2d.py)|QQ|样本 / 关系|线、面|标注|[关系](../charts/relationship/inference.py)|
|[线性回归与置信带 plot_regression](../examples/plot_regression.py)|QQ|样本 / 关系|线|置信区间、回归、标注|[关系](../charts/relationship/inference.py)|
|[二次拟合 polynomial_fitting](../examples/polynomial_fitting.py)|QQ|样本 / 拟合|线|标注|[拟合](../charts/fitting/polynomial_fitting.py)|
|[指数衰减拟合 univariate_fitting](../examples/univariate_fitting.py)|QQ|样本 / 拟合|线|标注|[拟合](../charts/fitting/univariate_fitting.py)|
|[配对一致性 plot_bland_altman](../examples/plot_bland_altman.py)|QQ|配对 / 一致性|点|标注|[统计](../charts/statistical/inference.py)|
|[预测残差 plot_residuals](../examples/plot_residuals.py)|QQ|配对 / 评价|点|标注|[统计](../charts/statistical/inference.py)|
|[年度变化 plot_line](../examples/plot_line.py)|QQ、TQ|有序 / 趋势|线|峰值标注、标注|[趋势](../charts/trend/line.py)|
|[阶梯响应 plot_step](../examples/plot_step.py)|QQ、TQ|有序 / 趋势|线|标注|[趋势](../charts/trend/series.py)|
|[离散采样 plot_stem](../examples/plot_stem.py)|QQ|有序 / 趋势|线|标注|[趋势](../charts/trend/series.py)|
|[滚动统计 plot_rolling](../examples/plot_rolling.py)|QQ、TQ|有序 / 趋势|线|标注|[趋势](../charts/trend/series.py)|
|[局部放大 plot_inset](../examples/plot_inset.py)|QQ|有序 / 趋势|线|局部放大、标注|[坐标与分面](../charts/layouts/series.py)|
|[正负偏差面积 plot_area](../examples/plot_area.py)|QQ、TQ|有序 / 趋势|线、面|标注|[趋势](../charts/trend/area.py)|
|[上升段峰值 get_peak](../examples/get_peak.py)|QQ|有序 / 特征|线|标注|[专项分析](../charts/specialized/features.py)|
|[显著峰位 find_data_peaks](../examples/find_data_peaks.py)|QQ|有序 / 特征|线|标注|[专项分析](../charts/specialized/features.py)|
|[稳定区间 get_plateau](../examples/get_plateau.py)|QQ|有序 / 特征|线|标注|[专项分析](../charts/specialized/features.py)|
|[双峰分量 peak_deconvolution](../examples/peak_deconvolution.py)|QQ|有序 / 特征|线|标注|[专项分析](../charts/specialized/features.py)|
|[重复观测均值与 95% 置信区间 plot_mean_ci](../examples/plot_mean_ci.py)|QQ、TQ|重复 / 不确定性|线、面、区间|置信区间、标注|[不确定性](../charts/uncertainty/series.py)|
|[均值拟合 fitting_functional_after_fetching](../examples/fitting_functional_after_fetching.py)|QQ|重复 / 不确定性|线|标注|[拟合](../charts/fitting/fitting_functional_after_fetching.py)|
|[年度测量与误差 plot_errorbar](../examples/plot_errorbar.py)|QQQ、TQQ|区间 / 不确定性|线、区间|误差棒、标注|[不确定性](../charts/uncertainty/series.py)|
|[测量上下界 plot_band](../examples/plot_band.py)|QQQQ、TQQQ|区间 / 不确定性|线、面、区间|标注|[不确定性](../charts/uncertainty/series.py)|
|[估计值与区间 plot_forest](../examples/plot_forest.py)|CQQQ|区间 / 不确定性|区间|误差棒、标注|[不确定性](../charts/uncertainty/inference.py)|
|[阶段进度 plot_timeline](../examples/plot_timeline.py)|CQQ|区间 / 进度|柱|标注|[比较](../charts/comparison/comparison.py)|
|[配对比较 plot_dumbbell](../examples/plot_dumbbell.py)|CQQ|配对 / 比较|区间|标注|[比较](../charts/comparison/comparison.py)|
|[两期斜率图 plot_slope](../examples/plot_slope.py)|CQQ|配对 / 比较|线|标注|[比较](../charts/comparison/slope.py)|
|[分类散点 plot_scatter_category](../examples/plot_scatter_category.py)|CQQ|分组 / 关系|点|标注|[关系](../charts/relationship/categories.py)|
|[样本编号 plot_scatter_mark_index](../examples/plot_scatter_mark_index.py)|CQQ|分组 / 关系|点|标注|[关系](../charts/relationship/categories.py)|
|[联合分布 plot_jointdistribution](../examples/plot_jointdistribution.py)|CQQ|分组 / 关系|点|标注|[关系](../charts/relationship/distributions.py)|
|[分组柱形 plot_grouped_bar](../examples/plot_grouped_bar.py)|CCQ、CTQ、CQQ+|汇总 / 比较|柱|标注|[比较](../charts/comparison/comparison.py)|
|[堆叠柱形 plot_stacked_bar](../examples/plot_stacked_bar.py)|CCQ、CTQ、CQQ+|汇总 / 比较|柱|堆叠、标注|[比较](../charts/comparison/comparison.py)|
|[五个时段的研究方向 plot_bubble_matrix](../examples/plot_bubble_matrix.py)|CCQ、CTQ|汇总 / 比较|点、矩阵|色彩映射、标注|[矩阵](../charts/matrix/comparison.py)|
|[测量矩阵 plot_heatmap](../examples/plot_heatmap.py)|CCQ、QQ+|汇总 / 比较、矩阵 / 相关|矩阵|色彩映射、标注|[矩阵](../charts/matrix/distributions.py)|
|[分组面积 plot_stackarea](../examples/plot_stackarea.py)|CTQ、QQQ+、TQQ+|汇总 / 比较、有序 / 趋势|线、面|堆叠、标注|[构成](../charts/composition/series.py)|
|[四组测量 plot_panels](../examples/plot_panels.py)|CTQ、QQQ+、TQQ+|汇总 / 比较、有序 / 趋势|线|分面、标注|[坐标与分面](../charts/layouts/series.py)|
|[分组均值拟合 fitting_multiple_functional_after_fetching](../examples/fitting_multiple_functional_after_fetching.py)|CQQ|重复 / 拟合|线|标注|[拟合](../charts/fitting/fitting_multiple_functional_after_fetching.py)|
|[多系列直线拟合 fitting_multiple_functional](../examples/fitting_multiple_functional.py)|CQQ|有序 / 拟合|线|标注|[拟合](../charts/fitting/fitting_multiple_functional.py)|
|[多系列回归 fitting_multiple_according_model](../examples/fitting_multiple_according_model.py)|CQQ|有序 / 拟合|线|标注|[拟合](../charts/fitting/fitting_multiple_according_model.py)|
|[多变量气泡 plot_bubble](../examples/plot_bubble.py)|QQQ、QQQQ|样本 / 关系|点|标注|[关系](../charts/relationship/comparison.py)|
|[三维散点 plot_scatter3d](../examples/plot_scatter3d.py)|QQQ、QQQQ|样本 / 关系|点|三维、标注|[三维数据图](../charts/three_dimensional/fields.py)|
|[三元组成 plot_ternary](../examples/plot_ternary.py)|CQQQ、QQQ|组成 / 构成|点|标注|[构成](../charts/composition/fields.py)|
|[螺旋轨迹 plot_trajectory3d](../examples/plot_trajectory3d.py)|QQQ|有序 / 轨迹|线|三维、标注|[三维数据图](../charts/three_dimensional/fields.py)|
|[三维曲面 plot_surface](../examples/plot_surface.py)|QQQ|网格 / 标量场|曲面|色彩映射、三维、标注|[三维数据图](../charts/three_dimensional/fields.py)|
|[标量场等值线 plot_contour](../examples/plot_contour.py)|QQQ|网格 / 标量场|线、面|色彩映射、标注|[空间](../charts/spatial/fields.py)|
|[三维网格 plot_wireframe](../examples/plot_wireframe.py)|QQQ|网格 / 标量场|曲面|三维、标注|[三维数据图](../charts/three_dimensional/fields.py)|
|[矢量场 plot_quiver](../examples/plot_quiver.py)|QQQQ|网格 / 向量场|矢量|标注|[空间](../charts/spatial/fields.py)|
|[流线场 plot_stream](../examples/plot_stream.py)|QQQQ|网格 / 向量场|矢量|标注|[空间](../charts/spatial/fields.py)|
|[数量与比率 plot_dual_axis](../examples/plot_dual_axis.py)|QQQ、TQQ|有序 / 趋势|线|双轴、标注|[坐标与分面](../charts/layouts/series.py)|
|[相关矩阵 plot_correlation](../examples/plot_correlation.py)|QQ+|矩阵 / 相关|矩阵|标注|[矩阵](../charts/matrix/inference.py)|
|[层次聚类树 dendrogram_clustering](../examples/dendrogram_clustering.py)|QQ+|矩阵 / 聚类|线|标注|[统计](../charts/statistical/statistics.py)|
|[凝聚聚类 agglomerative_clustering](../examples/agglomerative_clustering.py)|QQ+|矩阵 / 聚类|线|标注|[统计](../charts/statistical/statistics.py)|
|[主成分得分 pca_analysis](../examples/pca_analysis.py)|CQQ+|矩阵 / 降维|点|标注|[统计](../charts/statistical/statistics.py)|
|[主成分载荷 pca_loadings](../examples/pca_loadings.py)|CQQ+|矩阵 / 降维|点|标注|[统计](../charts/statistical/statistics.py)|
|[多指标比较 plot_radar](../examples/plot_radar.py)|CQQQ+|矩阵 / 比较|线、面|标注|[比较](../charts/comparison/fields.py)|
|[合成地形 plot_map](../examples/plot_map.py)|QQQ|空间 / 地图|点、线、面|局部放大、地图投影、分级设色、地理图层、色彩映射、标注|[空间](../charts/spatial/maps.py)|
|[阻尼振荡 plot_function](../examples/plot_function.py)|-|生成 / 理论|线|标注|[趋势](../charts/trend/function.py)|
|[区间反推标准差 calculate_std](../examples/calculate_std.py)|-|生成 / 理论|线|标注|[统计](../charts/statistical/extras.py)|
|[正态区间概率 calculate_probability](../examples/calculate_probability.py)|-|生成 / 理论|线|标注|[统计](../charts/statistical/extras.py)|
|[正态抽样 get_point_normal](../examples/get_point_normal.py)|-|生成 / 理论|点|标注|[统计](../charts/statistical/extras.py)|
|[主色提取 find_most_color_pixel](../examples/find_most_color_pixel.py)|-|图像 / 辅助|辅助|标注|[专项分析](../charts/specialized/extras.py)|
|[已有图添加渐变 change_imshow](../examples/change_imshow.py)|-|图像 / 辅助|辅助||[背景工具](../core/base.py)|
|[泰勒图 plot_taylor](../examples/plot_taylor.py)|QQ+|矩阵 / 评价|点、线|模型评价、相关、统计、标注|[统计](../charts/statistical/advanced.py)|
|[概率校准曲线 plot_calibration](../examples/plot_calibration.py)|CQ|配对 / 评价|点、线|模型评价、标注|[统计](../charts/statistical/advanced.py)|
|[自相关函数图 plot_acf](../examples/plot_acf.py)|Q|有序 / 相关|线、柱|时序、标注|[统计](../charts/statistical/advanced.py)|
|[Kaplan–Meier 生存曲线 plot_kaplan_meier](../examples/plot_kaplan_meier.py)|QC|配对 / 评价|线、区间|生存分析、不确定性、标注|[统计](../charts/statistical/advanced.py)|
|[回归影响诊断图 plot_influence](../examples/plot_influence.py)|QQQ|样本 / 评价|点|模型评价、标注|[统计](../charts/statistical/advanced.py)|
|[显著性分区漏斗图 plot_contour_funnel](../examples/plot_contour_funnel.py)|QQ|配对 / 不确定性|点、面|不确定性、标注|[统计](../charts/statistical/advanced.py)|
|[函数型箱线图 plot_functional_boxplot](../examples/plot_functional_boxplot.py)|QQ+|矩阵 / 分布|线、面、区间|不确定性、标注|[统计](../charts/statistical/advanced.py)|
|[列联表马赛克图 plot_mosaic](../examples/plot_mosaic.py)|CCQ|汇总 / 构成|面、矩阵|构成、标注|[统计](../charts/statistical/advanced.py)|
|[单样本 SHAP 贡献瀑布图 plot_shap_waterfall](../examples/plot_shap_waterfall.py)|CQ|有序 / 解释|柱|模型解释、标注|[统计](../charts/statistical/advanced.py)|
|[DET 检测错误权衡曲线 plot_det](../examples/plot_det.py)|CQ|配对 / 评价|线|模型评价、标注|[统计](../charts/statistical/advanced.py)|
|[遗址分区采样的欧氏 Voronoi 图 plot_voronoi](../examples/plot_voronoi.py)|QQ|空间 / 分区|点、线、面|空间采样、标注|[空间](../charts/spatial/advanced.py)|
|[风速等级风玫瑰图 plot_windrose_speed](../examples/plot_windrose_speed.py)|QQ|配对 / 方向|柱、面|风向、风速、标注|[空间](../charts/spatial/advanced.py)|
|[风羽场 plot_wind_barbs](../examples/plot_wind_barbs.py)|QQQQ|样本 / 向量场|矢量|方向、标注|[空间](../charts/spatial/advanced.py)|
|[气象站填图 plot_weather_stations](../examples/plot_weather_stations.py)|QQ+|空间 / 站点|点、矢量|空间、标注|[空间](../charts/spatial/advanced.py)|
|[多孔材料三维体素（示意掩码，不是显微 CT 实测或形貌重建） plot_voxels](../examples/plot_voxels.py)|QQQ+|网格 / 标量场|面、曲面|三维、标注|[三维数据图](../charts/spatial/advanced.py)|
|[不规则采样三角曲面 plot_trisurface](../examples/plot_trisurface.py)|QQQ|样本 / 标量场|曲面|三维、色彩映射、标注|[三维数据图](../charts/spatial/advanced.py)|
|[颜料 xy 色度位置比较（合成示例），底图取自 CIE 标准色度轨迹 plot_chromaticity](../examples/plot_chromaticity.py)|QQ|样本 / 关系|点、线、面|色度、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[Harris 地层关系：年轻地层在上、早期地层在下 plot_harris](../examples/plot_harris.py)|CC|配对 / 关系|线、面|考古、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[同一单位下，矿源参照和模拟样品的元素相对浓度曲线 plot_geochemical_spider](../examples/plot_geochemical_spider.py)|CQ+|汇总 / 比较|线、点|物源、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[TAS 风格通用分区图 plot_classification](../examples/plot_classification.py)|QQ|样本 / 关系|面、点|分类、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[下半球等面积极点密度，演示模拟构造面产状的双峰方向 plot_stereonet](../examples/plot_stereonet.py)|QQ|配对 / 方向|点、面|方向、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[外部定义晶向色键渲染示例：演示三角网与逐面颜色输入，非标准晶体 IPF 色键 plot_ipf_key](../examples/plot_ipf_key.py)|QQ|空间 / 关系|面|晶体学、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[岩盐型理想结构示意：显式晶胞基矢、分数坐标与球面半径，非实测结构参数 plot_crystal_cell](../examples/plot_crystal_cell.py)|QQQ+|样本 / 结构|点、线|三维、晶体学、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[外部网格可视化：基底上的模拟八边形晶体，不作 Wulff 平衡形貌计算 plot_crystal_morphology](../examples/plot_crystal_morphology.py)|QQQ|网格 / 结构|面、曲面|三维、晶体学、标注|[专项分析](../charts/specialized/materials_advanced.py)|
|[阻抗谱 Nyquist 示例：合成 RC 响应和理想参考曲线，明确 -Im(Z) 轴 plot_nyquist](../examples/plot_nyquist.py)|QQ|配对 / 关系|点、线|阻抗、标注|[专项分析](../charts/specialized/materials_advanced.py)|

## 专用示例与组合脚本
- 三维数据图 · [双特征交互效应图](../examples/recipes/interaction_surface.py)　[png](../examples/images/interaction_surface.png)
- 三维渲染 · [几何体、开孔与尺寸](../examples/rendering/solid_3d.py)　[png](../examples/images/solid_3d.png)
- 三维渲染 · [壁画贴图、原图放大与分层引线](../examples/rendering/mural_3d.py)　[png](../examples/images/mural_3d.png) · [svg](../examples/images/mural_3d.svg) · [pdf](../examples/images/mural_3d.pdf) · [无标注](../examples/images/mural_3d_clean.png)
- 三维渲染 · [瓶、毛笔与分层样块](../examples/rendering/coating_3d.py)　[png](../examples/images/coating_3d.png)
- 三维渲染 · [研钵、研杵与筛分](../examples/rendering/tools_3d.py)　[png](../examples/images/tools_3d.png)
- 三维渲染 · [粗糙度、反射与透射](../examples/rendering/material_3d.py)　[png](../examples/images/material_3d.png)
- 三维渲染 · [网格曲面与自定义面片](../examples/rendering/surface_3d.py)　[png](../examples/images/surface_3d.png)
- 三维渲染 · [透视相机、轮廓与聚光灯](../examples/rendering/optics_3d.py)　[png](../examples/images/optics_3d.png)
- 三维渲染 · [颗粒与浅皿](../examples/rendering/powder_3d.py)　[png](../examples/images/powder_3d.png)
- 不确定性 · [带误差带的多组折线图](../examples/recipes/error_band.py)　[png](../examples/images/error_band.png)
- 关系 · [多变量相关性网络图与环形互作](../examples/recipes/correlation_network.py)　[png](../examples/images/correlation_network.png)
- 关系 · [层次聚类网络与模块互作](../examples/recipes/cluster_network.py)　[png](../examples/images/cluster_network.png)
- 关系 · [环形连线与分区标注 · Circos](../examples/recipes/circos_links.py)　[png](../examples/images/circos_links.png)
- 关系 · [逐边线型与颜色：圆形网络的可靠性分级](../examples/recipes/network_edge_styles.py)　[png](../examples/images/network_edge_styles.png)
- 分布 · [配对箱线图与个体轨迹](../examples/recipes/paired_box.py)　[png](../examples/images/paired_box.png)
- 图像 · [图像放大镜与像素反查](../examples/recipes/image_magnifier.py)　[png](../examples/images/image_magnifier.png)
- 图像 · [图像校正、裁剪、蒙版与处理记录](../examples/recipes/image_comparison.py)　[png](../examples/images/image_comparison.png)
- 图像 · [图像比例尺与圆形裁剪](../examples/recipes/image_scale_bar.py)　[png](../examples/images/image_scale_bar.png)
- 图像 · [壁画二维投影与局部放大](../examples/drawing/mural_2d.py)　[png](../examples/images/mural_2d.png) · [svg](../examples/images/mural_2d.svg) · [pdf](../examples/images/mural_2d.pdf) · [无标注](../examples/images/mural_2d_clean.png)
- 图像 · [导入、剪裁与四角透视](../examples/drawing/image.py)　[png](../examples/images/image.png) · [svg](../examples/images/image.svg) · [pdf](../examples/images/image.pdf)
- 图像 · [样块表面贴图与原图定位](../examples/drawing/surface_image.py)　[png](../examples/images/surface_image.png) · [svg](../examples/images/surface_image.svg) · [pdf](../examples/images/surface_image.pdf)
- 图像 · [透视贴图、原图定位与表面坐标](../examples/recipes/surface_texture.py)　[png](../examples/images/surface_texture.png)
- 布局 · [共享色标与自由嵌套布局](../examples/recipes/shared_scale.py)　[png](../examples/images/shared_scale.png)
- 布局 · [共享轴与局部放大](../examples/layouts/panels.py)　[png](../examples/images/panels.png)
- 布局 · [同一壁画的二维投影与三维渲染对照](../examples/recipes/mixed_layout.py)　[png](../examples/images/mixed_layout.png)
- 布局 · [拟合与区间叠加](../examples/layouts/layers.py)　[png](../examples/images/layers.png)
- 布局 · [散点图与连续色标](../examples/layouts/axes.py)　[png](../examples/images/axes.png)
- 布局 · [断轴柱状图与误差棒](../examples/layouts/broken.py)　[png](../examples/images/broken.png)
- 布局 · [毫米网格、跨列与共享图例](../examples/recipes/multi_panel.py)　[png](../examples/images/multi_panel.png)
- 布局 · [海报与主题对照](../examples/recipes/poster_figure.py)　[png](../examples/images/poster_figure.png)
- 拟合 · [回归拟合图与独立测试集评价](../examples/recipes/regression_fit.py)　[png](../examples/images/regression_fit.png)
- 构成 · [卡通风格三元图与分组百分比刻度](../examples/recipes/ternary_cartoon.py)　[png](../examples/images/ternary_cartoon.png)
- 标注 · [多曲线交点与阈值标注](../examples/recipes/multiple_curves.py)　[png](../examples/images/multiple_curves.png)
- 标注 · [局部放大与坐标变换](../examples/recipes/local_zoom.py)　[png](../examples/images/local_zoom.png)
- 标注 · [散点回归、拟合方程与文字避让](../examples/recipes/scatter_regression.py)　[png](../examples/images/scatter_regression.png)
- 标注 · [显著性括号和区间说明](../examples/recipes/significance.py)　[png](../examples/images/significance.png)
- 标注 · [热图叠加局部图片、轮廓、文字与任意曲线](../examples/recipes/overlay_image_marks.py)　[png](../examples/images/overlay_image_marks.png)
- 标注 · [自由标注与显著性](../examples/annotations/marks.py)　[png](../examples/images/marks.png)
- 标注 · [轻量叠图：曲线、散点、区间带、柱形插图与关键点标注](../examples/recipes/lightweight_overlays.py)　[png](../examples/images/lightweight_overlays.png)
- 模型工作流 · [多层材料界面、胶结网络与湿润迁移机制插画及高清审阅](../examples/recipes/interface_mechanism_review.py)　[png](../examples/images/interface_mechanism_review.png) · [svg](../examples/images/interface_mechanism_review.svg) · [pdf](../examples/images/interface_mechanism_review.pdf)
- 模型工作流 · [检索、校验与论文折线图](../examples/recipes/publication_line.py)　[png](../examples/images/publication_line.png)
- 模型工作流 · [模型完整绘图工作流：查找、参数协议、预检、绘图、验图、修复、导出](../examples/recipes/model_workflow.py)　[png](../examples/images/model_workflow.png)
- 模型工作流 · [科研中英混排：宋体与 Times New Roman，真实化学式上下标](../examples/recipes/font_typography.py)　[png](../examples/images/font_typography.png)
- 比较 · [多组别方差分析图](../examples/recipes/anova_groups.py)　[png](../examples/images/anova_groups.png)
- 比较 · [游泳图与事件标记](../examples/recipes/swimmer.py)　[png](../examples/images/swimmer.png)
- 矩阵 · [Mantel 检验热图与距离关联](../examples/recipes/mantel_heatmap.py)　[png](../examples/images/mantel_heatmap.png)
- 矩阵 · [多分组相关性热图与共享色标](../examples/recipes/group_heatmap.py)　[png](../examples/images/group_heatmap.png)
- 矩阵 · [多轨环形热图与互作连线](../examples/recipes/circos_tracks.py)　[png](../examples/images/circos_tracks.png)
- 矩阵 · [对角线热图与距离分层](../examples/recipes/diagonal_heatmap.py)　[png](../examples/images/diagonal_heatmap.png)
- 矩阵 · [离散型热图与分组注释](../examples/recipes/discrete_heatmap.py)　[png](../examples/images/discrete_heatmap.png)
- 矩阵 · [综合类热图与样品分组条](../examples/recipes/annotated_heatmap.py)　[png](../examples/images/annotated_heatmap.png)
- 科研地图 · [交通图 道路线方向箭头及 Shapefile](../examples/recipes/map_roads.py)　[png](../examples/images/map_roads.png)
- 科研地图 · [分级设色图 GeoPackage 与地震计数](../examples/recipes/map_classes.py)　[png](../examples/images/map_classes.png)
- 科研地图 · [地形图与测地比例尺](../examples/recipes/map_terrain.py)　[png](../examples/images/map_terrain.png)
- 科研地图 · [地质图 板块边界模型与地震震中](../examples/recipes/map_geology.py)　[png](../examples/images/map_geology.png)
- 科研地图 · [多图层综合地图与局部放大](../examples/recipes/map_overlay.py)　[png](../examples/images/map_overlay.png)
- 科研地图 · [水系图与自定义区域裁剪](../examples/recipes/map_water.py)　[png](../examples/images/map_water.png)
- 科研地图 · [研究区概况图与区域定位图](../examples/recipes/map_study_area.py)　[png](../examples/images/map_study_area.png)
- 科研地图 · [遗址与矿源 Excel 点位及路线示意](../examples/recipes/map_sites.py)　[png](../examples/images/map_sites.png)
- 科研地图 · [龟兹石窟地质与绿洲图 · 克孜尔、库木吐喇、克孜尔尕哈、森木塞姆](../examples/recipes/map_kucha.py)　本地预览（可选）· 需另行提供地图资源
- 统计 · [多组别火山图与共同阈值](../examples/recipes/volcano_panels.py)　[png](../examples/images/volcano_panels.png)
- 说明图 · [AND、NOT、OR 组合信号示意](../examples/drawing/logic_gates.py)　[png](../examples/images/logic_gates.png)
- 说明图 · [RC低通测量概念电路：符号及命名端口，非电路仿真](../examples/drawing/analog_circuit.py)　[png](../examples/images/analog_circuit.png)
- 说明图 · [二维材质、渐变和表面纹理](../examples/recipes/material_section.py)　[png](../examples/images/material_section.png)
- 说明图 · [保存方式与层次对照](../examples/drawing/section.py)　[png](../examples/images/section.png) · [svg](../examples/images/section.svg) · [pdf](../examples/images/section.pdf)
- 说明图 · [分层结构爆炸图与尺寸](../examples/recipes/exploded_view.py)　[png](../examples/images/exploded_view.png)
- 说明图 · [分支流程](../examples/drawing/flow.py)　[png](../examples/images/flow.png) · [svg](../examples/images/flow.svg) · [pdf](../examples/images/flow.pdf)
- 说明图 · [剖面纹理与材料分层](../examples/recipes/layer_structure.py)　[png](../examples/images/layer_structure.png)
- 说明图 · [半径与直径标注](../examples/drawing/radial_dimensions.py)　[png](../examples/images/radial_dimensions.png)
- 说明图 · [反射光谱采集光路与测量角](../examples/drawing/reflectance.py)　[png](../examples/images/reflectance.png) · [svg](../examples/images/reflectance.svg) · [pdf](../examples/images/reflectance.pdf)
- 说明图 · [合成数字时序：时钟、使能、总线、未知/高阻状态](../examples/drawing/digital_timing.py)　[png](../examples/images/digital_timing.png)
- 说明图 · [命名锚点与随动连接：移动节点后连接自动更新](../examples/drawing/anchor_connections.py)　[png](../examples/images/anchor_connections.png)
- 说明图 · [地层柱状图与粒度剖面](../examples/drawing/stratigraphy.py)　[png](../examples/images/stratigraphy.png) · [svg](../examples/images/stratigraphy.svg) · [pdf](../examples/images/stratigraphy.pdf)
- 说明图 · [实验装置组合与引线](../examples/recipes/experimental_setup.py)　[png](../examples/images/experimental_setup.png)
- 说明图 · [流程说明图与等距复制](../examples/recipes/process_diagram.py)　[png](../examples/images/process_diagram.png)
- 说明图 · [矿物制样流程](../examples/drawing/process.py)　[png](../examples/images/process.png) · [svg](../examples/images/process.svg) · [pdf](../examples/images/process.pdf)
- 说明图 · [考古探方与分层采样布点](../examples/drawing/sampling_grid.py)　[png](../examples/images/sampling_grid.png) · [svg](../examples/images/sampling_grid.svg) · [pdf](../examples/images/sampling_grid.pdf)
- 说明图 · [自动DAG分层与节点分组](../examples/drawing/dag_layout.py)　[png](../examples/images/dag_layout.png)
- 说明图 · [自由路径与标注](../examples/drawing/freeform.py)　[png](../examples/images/freeform.png) · [svg](../examples/images/freeform.svg) · [pdf](../examples/images/freeform.pdf)
- 说明图 · [草稿、正式输出与平铺纹理](../examples/recipes/draft_preview.py)　[png](../examples/images/draft_preview.png)
- 说明图 · [薄凸透镜两条近轴主光线，给定参数精确按薄透镜公式求像](../examples/drawing/thin_lens.py)　[png](../examples/images/thin_lens.png)
- 说明图 · [表层状态对照](../examples/drawing/blocks.py)　[png](../examples/images/blocks.png) · [svg](../examples/images/blocks.svg) · [pdf](../examples/images/blocks.pdf)
- 说明图 · [颗粒分割与等效圆直径](../examples/drawing/particle_analysis.py)　[png](../examples/images/particle_analysis.png) · [svg](../examples/images/particle_analysis.svg) · [pdf](../examples/images/particle_analysis.pdf)
- 趋势 · [面积走势与末期排名](../examples/recipes/area_rank.py)　[png](../examples/images/area_rank.png)
