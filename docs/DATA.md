# 数据输入与结果

变量描述一行观察的属性。先用 recommend 筛选，再看 describe 返回的 example、parameters、keyword_options 和 similar。列名仅在指定 data 时解释为引用。布尔列默认 C，整数年份需声明 T，编号可用 roles 排除。

|输入情形|调用|约束|
|---|---|---|
|向量|p.plot_line(x, y) 或 p.plot_step(x=x, y=y)|长度一致，保留输入顺序|
|按列|p.plot_scatter(data=df, x="温度", y="强度")|两列同时指定|
|宽表|p.plot_box(data=df)|历史 data_dic 方法按单表接收|
|多表|p.plot_line(data={"甲": a, "乙": b}, show_in_one=True)|字典的值均为 DataFrame|
|分组|p.plot_raincloud(data=df, group="组别", value="读数")|每组需有足够样本估计密度|
|配对|p.plot_slope(data=df, labels="组", before="前", after="后")|每行一对，不自动按 ID 匹配|
|三元|p.plot_ternary(data=df)|三列非负，单行总和须大于零|
|矩阵|p.plot_correlation(data=df)|保留数值列，相关系数由方法计算|

重复观测 samples=(R,N)，每行一次重复，每列对应横轴；网格 z/u/v=(len(y),len(x))。预检会提示错误维度，不自动转置。需要变形时显式转换。缺测、重复坐标、权重和配对关系须事先确认。部分原有统计方法保留各自处理缺测的方式。

```python
from plotforge.data import grid, matrix, grouped, repeated
# 每条记录包含两个坐标和一个高度
x, y, z = grid(df, "横坐标", "纵坐标", "高度")
p.plot_contour(x, y, z)
# 下列各行分别演示不同表格
p.plot_bubble_matrix(matrix(df, "地区", "年份", "数量"))
p.plot_strip(grouped(df, "标签", "观测"))
p.plot_mean_ci(*repeated(df, "时间", ["重复1", "重复2", "重复3"]))
```

## 结果协议

Plotter(show=False, result="unified") 对绘图方法返回 PlotResult。也可在单次调用传 result="unified"。旧脚本默认 legacy，最近一次结果保存在 p.last_result。静态辅助函数 change_imshow 继续直接修改当前坐标轴。只计算而未创建图时 figures 为空。

|属性或方法|含义|
|---|---|
|figures、figure|本次全部图、最后一张图|
|axes、artists|最后一张图的坐标轴及主要图元|
|statistics|保留原方法的非 Figure 返回值，未计算时为 None|
|data|调用时绑定的数据与参数，可能引用原数组|
|saved_paths|仅本次导出路径，实例 p.saved_paths 记录自动保存的历史路径|
|annotate(*marks)|继续添加标注，已有文件不自动更新|
|save(path, dpi=300)|保存最后一张图，重名递增|

延伸阅读见 [API](API.md) 与 [组合示例](RECIPES.md)。
