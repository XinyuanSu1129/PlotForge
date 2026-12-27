# 期刊图例与模型解释

在源码目录执行 `python3 examples/recipes/regression_fit.py --all`。按下表点击脚本可查看每张图的完整调用。保留 examples 的目录结构，脚本通过 regression_fit.py 共用样式和保存设置。图片保存至 examples/images，重名自动编号。研究区图需要安装 `plotforge[maps]`。

## 颜料老化回归分析

|图|入口|输入与读图|
|---|---|---|
|[回归拟合](../examples/recipes/regression_fit.py)|regression|1200 条训练数据和 400 条独立测试数据。横轴是模拟观测，纵轴是模型预测。虚线为一致线，实线为测试集拟合，阴影为拟合均值的 95% 自助法置信带。R² 和 RMSE 直接比较测试值与预测值。|
|[SHAP 总览](../examples/plot_shap_summary.py)|shap_summary|features 与 shap_values 均为样本 × 特征。按平均绝对贡献排序，左侧数字为该均值，颜色在每列内独立归一。|
|[交互强度气泡](../examples/plot_interaction_matrix.py)|interaction_matrix|values 为逐样本对称张量 (N,P,P) 时先取绝对值再求均值，也可直接传非负对称强度矩阵。下三角看面积，上三角读数，主效应不参与缩放。|
|[单特征依赖](../examples/plot_dependence.py)|dependence|x 为特征值，y 为贡献，color_values 可指定同一样本的第二特征。bins=0 关闭中位线。|
|[双特征交互](../examples/recipes/interaction_surface.py)|contour|横轴为湿度，纵轴为照度，仅展示完整乘积项，已剔除主效应。|

五个脚本共用固定种子。模型是含全部两两乘积的线性回归。在独立、零均值的标准化特征背景下，缺任意一个变量的乘积项期望为零，因此每个参与者获得一半贡献。对角元素是主效应，非对角元素是对半分摊的交互，每行求和得到相应特征的 SHAP 值。代码逐样本检查截距加贡献总和等于预测值。该解析算法仅适用于本例假设。其他模型请提供与样本、输出及特征顺序对应的解释值，先选择单一输出。模型解释不推断因果。

## 构成、比较与空间

- [多阶段桑基图](../examples/plot_sankey.py) 按色层、候选矿物和检测结果展示 184 件模拟样品。每行给出一条完整路径与正权重 `values`，相同路径累加，各列按首次出现排列。流带颜色始终代表起始色层。
  - 双列图只需 `source`、`target` 和 `values`。示例使用 `data=flows, source="色层", via="候选矿物", target="检测结果", values="样品数"` 增加中间列。
  - 多个中间阶段按从左到右的顺序传入 `via=[stage1, stage2]`，每个阶段均为与权重等长的序列。不要把相邻阶段的汇总表纵向拼接，否则会重复计算样品。
- [双 Y 轴图](../examples/plot_dual_axis.py) 默认以柱形和折线分别表示抽检量与合格率。传入 `left_kind="line"` 可切换为双折线。
- [卡通三元图](../examples/recipes/ternary_cartoon.py) 用 cartoon=True 开启描边与阴影，show_ticks=True 显示百分比。顶点依次为左下、右下、上方，每行独立归一，groups 按首次出现取色。图形样式不移动数据点。
- [研究区概况](../examples/recipes/map_study_area.py) 采用包内真实区域数据。主图为 UTM 10N，定位图为经纬度坐标。图框经反投影定位，河湖独立着色。地形为区域级 z6 采样，精度不适用于遗址测绘。来源及许可见 [资源清单](../plotforge_maps/manifest.json)。
- [UpSet 交集](../examples/plot_upset.py) 每行一个对象，列为集合，圆点表示成员。每根柱仅统计完整模式相同的行，全零行也单列。颜色按所含集合数循环，集合总数见行标签，同一对象可以计入多个集合，不能直接相加得到样品数。
- [火山图](../examples/plot_volcano.py) 使用有符号效应与概率。双侧阈值均含等号，概率须大于零且不超过 1。示例用独立模拟组做 Welch 检验及 BH 校正，绘图函数不自行校正。

除地图外，所有案例使用模拟数据。运行 `pf.schema("shap_summary")` 查询协议，或 `pf.example_paths("interaction_surface")` 找组合脚本。组合示例名不传给 pf.plot。
