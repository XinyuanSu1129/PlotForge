# PlotForge：面向模型的调用指南 (2.4.0)

先安装包（项目根目录 `python -m pip install .`），或从名为 plotforge 的源码目录的父目录导入。可直接参考 [完整模型绘图示例](examples/recipes/model_workflow.py)。

## 五步工作流
1. 先确认真实数据与研究目的（每行是什么；Q 数值/C 类别/T 时间；是否配对或重复），默认不汇总、不排序、不填补。
2. 用 `pf.search("自然语言需求", variables="QQ")[:5]` 搜索，或 `pf.recommend("QQ", structure="配对")` 精确筛选。图片 I、说明图 G、三维 S、矩阵 M。未命中时去掉变量筛选、换同义词。
3. 对候选先查 `pf.schema(name, compact=True)`：结构化数据形状、原参数、默认值、单位、别名、约束及示例路径；也可用 `pf.parameters(name)` 查看兼容接口。`pf.example_paths(name)` 找单个脚本和示例图。组合示例名不能作为 plot 方法。用 `pf.describe(name)` 获取完整单方法卡，而非读取整个 catalog.json。用 `pf.example_info(name)` 确认示例是否需要外置资源；external_data 不能假设已安装。
4. 首选 `pf.diagnose(name, *args, config=cfg, **kwargs)` 预检，检查 `ok` 和 `error` 的 method、parameter、expected、actual、suggestion；修正具体参数后再次预检。也可使用抛异常的 `pf.validate(...)`，预检成功后用同样参数调用 `pf.plot(...)`。预检不会绘图/拟合，不保证所有统计条件或第三方后端均可执行。
5. 先运行 `r.check_quality()`，查看具体 `issues` 与修改建议（不自动更改数据）；再检查 `r.preview(dpi=100)`，确认范围、标注、比例尺、图例与视觉质量；`r.save("figure.pdf")` 或 PNG（默认避免重名覆盖）。未绘图的计算型结果读 `r.statistics`。

## 统一参数
```python
import plotforge as pf
cfg = pf.settings(preset="publication", canvas={"size":(7,4)},
                  x={"label":"Year"}, frame={"direction":"in"}, export={"dpi":300})
r = pf.plot("line", [2023,2024,2025], [8,11,14],
            config=cfg, line_color="#985443", line_width=2, marker="o", marker_size=5)
report = r.check_quality()
print(report["issues"])
r.save("trend.pdf")
```
- 通用画布/轴/字体/图例/导出用 config；图型选择性参数用 kwargs 或 style 字典（不可重复）。
- `line_width`、`line_style`、`line_color`；`marker`、`marker_size` (直径 pt)、`point_area` (散点面积 pt²)、`bar_width`、`colormap`、`colorbar_label`、`confidence_level=.95`。仅用该方法列出的参数。通用配色用 `config.canvas.palette`，不假定每图支持 color。
- 旧名字 linewidth/lw、linestyle/ls、s 等仍可用；不要混用同义参数。旧 confidence 在 mean_ci 用比例、regression 用百分数；新 confidence_level 始终 0–1。
- 配对散点/折线的一组一维 x/y 需等长，多系列可分别有不同采样数量；mean_ci samples=(重复次数, 横坐标数)；ternary parts=(观测数,3)；网格 z/u/v=(len(y),len(x))；柱组、多曲线矩阵每行系列。明确转置，不猜数据含义。
- 数据表：`pf.scatter("温度","强度",data=df)`；长表转矩阵用 `plotforge.data.matrix`，重复测量用 repeated，分组用 grouped。数字年份需要显式角色 T。

## 其它任务入口
Figure：自由叠图（同样支持 line_width、point_area 等）；PlotResult 编辑；Layout：物理尺寸 mm；Drawing：二维科研示意图（line_width、fill_color、font_size）；Photo：图片处理（角点像素顺序左上、右上、右下、左下）；rendering.Scene：真正三维渲染（独立 Blender 后端，非实测）。这些 API 的坐标/尺寸及参数含义各自不同，不把 pt、px、mm 或场景单位混为一谈。
- [调用与参数](docs/API.md) / [结构化协议](docs/SCHEMA.md) / [统一名称表](docs/PARAMETER_NAMES.md) / [数据](docs/DATA.md) / [自动质检](docs/QUALITY.md)
- [编辑](docs/EDITING.md) / [排版](docs/LAYOUT.md) / [图像](docs/IMAGING.md) / [说明图](docs/DRAWING.md) / [三维](docs/RENDERING.md)
- [组合示例](docs/RECIPES.md) / [离线图册](examples/gallery.html)

## 科研地图
- 先读 [地图协议与七个示例](docs/MAPS.md)，查 `pf.schema("map", compact=True)["map_layer"]`。用 `pf.plot("map", layers=[...])`，检索到 map_overlay 等名称时通过 `pf.example_paths` 找脚本。保留旧的 map_tif 用法。
- 先确认研究范围、坐标基准、记录时间和数据许可。表格默认 WGS84，经度在前，投影坐标须声明 source_crs。没有来源的点线必须标为示意。板块模型不可当作断层实测线。
- 使用 plotforge_maps 独立资源，按需显式下载。龟兹本地研究案例 `map_kucha` 需设置 PLOTFORGE_KUCHA_MAPS 或本地 maps 链接；不要假定其他电脑存在私有地图文件。公开可复现案例为 map_study_area。检查点位、栅格覆盖、图层顺序、标注警告、比例尺和方向，再运行 check_quality 并预览。无 GIS 时普通绘图仍可用。

## 期刊图与模型解释
先读 [输入与读图约定](docs/JOURNAL.md)。SHAP 总览用 shap_summary，交互张量用 interaction_matrix，特征依赖用 dependence。贡献矩阵必须同一批样本、特征顺序与模型输出。回归示例的解析公式仅适用于脚本里的独立零均值背景与交叉项模型。
- 构成用 sankey 或 ternary，集合交集用 upset，效应与显著性用 volcano。卡通三元图给 ternary 传 cartoon=True，双折线给 dual_axis 传 left_kind="line"。
- regression_fit、interaction_surface、sankey_dual、ternary_cartoon、map_study_area 是组合示例，用 pf.example_paths 查找。

## 期刊案例检索
参考 [25 项案例对照](docs/JOURNAL_CASES.md)。network 使用非有向对称矩阵，圆周布局 circular=True，自定义 positions 仅用于普通节点图。polar_heatmap 行从内向外、列顺时针。nested_circles 仅子项面积可比较。manhattan 的 p_threshold 由用户或分析脚本指定。模拟编号与等宽扇区不表示实测位点。统计图先确认独立或配对、置换方式及多重校正。

## 失败后如何调整参数
```python
report = pf.diagnose("line", [1, 2, 3], [4, 5])
print(report["error"])  # parameter: x, y；actual: 两列长度；suggestion: 核对配对关系
```
只调整模型自行选择的显示参数或有来源证明的数据格式。不为让代码运行而填造观测、改变科学阈值或随意删除异常值。参数未知时查看 schema；底层绘制失败保留原 traceback 并核对后端依赖。
期刊配色可用 `preset="journal_inward"`（四框内刻度）或 `preset="journal_outward"`（外刻度）。
