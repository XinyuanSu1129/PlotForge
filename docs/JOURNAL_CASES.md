# 25 个期刊案例的 Python 对照

依据[公开案例目录](https://github.com/ixxmu/mp_duty/issues/7641)按顺序整理。脚本为 PlotForge 独立实现，采用模拟数据演示可视化结构。第 10 至 13 项以编号或变量模拟关系，扇区等宽，不编码实际基因组长度、位点或生物学证据。第 12、13 项与第 15、16 项各共用一套脚本。运行示例请保留 examples 目录结构。

|序号|用途|可运行脚本|预览|说明|
|---|---|---|---|---|
|1|估计与误差|[plot_errorbar](../examples/plot_errorbar.py)|[PNG](../examples/images/plot_errorbar.png)|复用误差棒参数，区分上下偏差|
|2|哑铃比较|[plot_dumbbell](../examples/plot_dumbbell.py)|[PNG](../examples/images/plot_dumbbell.png)|保留原有配对比较|
|3|多组火山|[volcano_panels](../examples/recipes/volcano_panels.py)|[PNG](../examples/images/volcano_panels.png)|共同阈值和坐标轴，P 值未校正|
|4|曼哈顿图|[plot_manhattan](../examples/plot_manhattan.py)|[PNG](../examples/images/plot_manhattan.png)|段内位置保留间距，按首次出现顺序拼接|
|5|配对箱线|[paired_box](../examples/recipes/paired_box.py)|[PNG](../examples/images/paired_box.png)|宽表每行一件样品，连线展示变化|
|6|云雨分布|[plot_raincloud](../examples/plot_raincloud.py)|[PNG](../examples/images/plot_raincloud.png)|复用密度、箱线与原始点|
|7|游泳图|[swimmer](../examples/recipes/swimmer.py)|[PNG](../examples/images/swimmer.png)|在时间条上增加两种事件|
|8|面积与排名|[area_rank](../examples/recipes/area_rank.py)|[PNG](../examples/images/area_rank.png)|按末期值降序堆叠，旁注末期名次|
|9|多组方差分析|[anova_groups](../examples/recipes/anova_groups.py)|[PNG](../examples/images/anova_groups.png)|用独立模拟样本计算单因素 F 检验，黑线为均值上下一个样本标准差|
|10|跨区环形连接|[circos_links](../examples/recipes/circos_links.py)|[PNG](../examples/images/circos_links.png)|等角扇区模拟跨区连接|
|11|环形多轨热图|[circos_tracks](../examples/recipes/circos_tracks.py)|[PNG](../examples/images/circos_tracks.png)|三层色带与连线共用编号|
|12|环形互作|[correlation_network](../examples/recipes/correlation_network.py)|[PNG](../examples/images/correlation_network.png)|用相关系数示范有符号关联|
|13|多变量相关网络|[correlation_network](../examples/recipes/correlation_network.py)|[PNG](../examples/images/correlation_network.png)|实际计算模拟变量的相关矩阵，按绝对值筛边|
|14|节点链接|[plot_network](../examples/plot_network.py)|[PNG](../examples/images/plot_network.png)|直接指定三列节点位置|
|15|模块连接|[cluster_network](../examples/recipes/cluster_network.py)|[PNG](../examples/images/cluster_network.png)|按聚类结果着色，保留部分跨组关系|
|16|聚类网络|[cluster_network](../examples/recipes/cluster_network.py)|[PNG](../examples/images/cluster_network.png)|从样品距离计算 Ward 层次聚类|
|17|嵌套圆|[plot_nested_circles](../examples/plot_nested_circles.py)|[PNG](../examples/images/plot_nested_circles.png)|父圈表示类别，叶圆面积与数值成正比|
|18|多阶段桑基|[plot_sankey](../examples/plot_sankey.py)|[PNG](../examples/images/plot_sankey.png)|按色层、候选矿物和检测结果追踪同一批样品|
|19|离散热图|[discrete_heatmap](../examples/recipes/discrete_heatmap.py)|[PNG](../examples/images/discrete_heatmap.png)|四档色块共用分类图例|
|20|距离关联热图|[mantel_heatmap](../examples/recipes/mantel_heatmap.py)|[PNG](../examples/images/mantel_heatmap.png)|Mantel 双侧置换 999 次，线宽随 r 的绝对值 增大，橙线表示原始 p < 0.05，六次比较未作多重校正|
|21|相关热图|[plot_correlation](../examples/plot_correlation.py)|[PNG](../examples/images/plot_correlation.png)|复用 Pearson、Spearman 与三角遮罩|
|22|对角热图|[diagonal_heatmap](../examples/recipes/diagonal_heatmap.py)|[PNG](../examples/images/diagonal_heatmap.png)|旋转上三角矩阵，隐藏主对角线|
|23|分组相关热图|[group_heatmap](../examples/recipes/group_heatmap.py)|[PNG](../examples/images/group_heatmap.png)|三个阶段共用色标|
|24|综合热图|[annotated_heatmap](../examples/recipes/annotated_heatmap.py)|[PNG](../examples/images/annotated_heatmap.png)|样品分组色条与行标准化矩阵对齐|
|25|极坐标热图|[plot_polar_heatmap](../examples/plot_polar_heatmap.py)|[PNG](../examples/images/plot_polar_heatmap.png)|顺时针月份与由内向外的监测点|

## 复用方法

使用 `pf.plot("network", values=weights, circular=True, threshold=.5)` 绘制等角环形弦线。输入为对称方阵，忽略自环，零表示无边。普通节点布局可给 positions 指定每行两个坐标。groups 控制节点着色。分组名和节点标签宜简短。

使用 `pf.plot("polar_heatmap", values=table, gap=45)` 绘制开口角为 45° 的极坐标矩阵。需要留出足够空间显示行名。嵌套圆适合少量同级子项，数值悬殊时可关掉 show_values，避免小圆的文字相互遮挡。

在组合图中使用 pf.Figure 或在 PlotResult 的坐标轴添加标注。组合脚本名用于 pf.example_paths。更多说明见[回归与模型解释](JOURNAL.md)。

普通与圆形 network 均支持 `edge_styles` 逐边样式（不改变权重）。示例见[逐边线型](../examples/recipes/network_edge_styles.py)与[叠图协议](OVERLAYS.md)。
