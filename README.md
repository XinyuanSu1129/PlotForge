# PlotForge 科研绘图

[打开离线图册](examples/gallery.html) · [按数据选图](examples/README.md) · [参数手册](PARAMETERS.md)

[科研地图与七个可运行示例](docs/MAPS.md) · 在源码根目录安装可选依赖 `python3 -m pip install '.[maps]'`。

## 2.4.0 快速开始

[期刊图例](docs/JOURNAL.md) 包含回归分析与 SHAP、多阶段桑基图、双 Y 轴图、卡通三元图和研究区概况。

模型首次使用请读 [AGENTS.md](AGENTS.md)，常用 [统一命名表](docs/PARAMETER_NAMES.md)。2.4 新增所有 120 个数据图/辅助方法的结构化参数协议，以及非破坏式绘图布局质检。

在源码父目录直接导入（目录名应为小写 plotforge），或执行 `python3 -m pip install ./plotforge`。GitHub 克隆后也可在项目根目录执行 `python3 -m pip install .`。请准备 Times New Roman 和宋体。普通二维绘图不启动三维后端。

```python
import plotforge as pf

print(pf.search("折线图", variables=["X", "Y"], kind="plot"))
print(pf.schema("line", compact=True)) # JSON 可序列化的单方法协议
print(pf.example_paths("line"))       # 脚本与效果图
x, y = [0, 1, 2, 3], [1, 4, 2, 3]
cfg = pf.settings(preset="publication", x={"label": "Time (s)"}, y={"limits": (0, 5)})
assert pf.diagnose("line", x, y, config=cfg)["ok"]  # 失败可读 error 的参数、实际值、期望与建议
r = pf.line(x, y, config=cfg, style={"line_color": "#984938", "marker": "o"})
r.add_circle((1, 4), 9, mode="points", name="peak")
r.add_text((1, 4), "峰值", offset=(0, 18))
r.update("peak", markersize=22)
report = r.check_quality()           # 文字、裁切、字号、图例遮挡等
print(report["issues"])               # 确认并调整；不会修改数据
r.preview("quick.png", dpi=100)
r.save("figure.pdf")
```

完整模型工作流见 [model_workflow.py](examples/recipes/model_workflow.py)，其中演示如何发现并调整故意重叠的文字。

## 按目的定位

|目标|入口|文档和示例|
|---|---|---|
|寻找图型|recommend、describe|[方法速查](docs/CHARTS.md) · [静态索引](catalog.json)|
|绘制观测数据|Plotter|[数据与返回值](docs/DATA.md) · [参数](PARAMETERS.md)|
|自由叠图、共享轴、断轴|Figure|[图层与主题](docs/STYLES.md) · [组合示例](examples/layouts/layers.py)|
|圈选、箭头、尺寸、显著性|Style.annotations|[标注手册](docs/ANNOTATIONS.md) · [示例](examples/annotations/marks.py)|
|制作 PPT 和海报说明图|Drawing|[画布与部件](docs/DRAWING.md) · [剖面](examples/drawing/section.py) · [立体](examples/drawing/blocks.py) · [流程](examples/drawing/process.py)|
|导入、裁剪照片，贴合样块或四角|Drawing.image、Drawing.surface_image|[贴图参数](docs/DRAWING.md#图片裁剪与表面贴图) · [裁剪](examples/drawing/image.py) · [顶面贴图与原图标注](examples/drawing/surface_image.py)|
|三维样块、器皿、颗粒、光影|plotforge.rendering.Scene|[渲染手册](docs/RENDERING.md) · [三维贴图](examples/rendering/mural_3d.py) · [二维对照](examples/drawing/mural_2d.py)|

|结构化单方法协议|schema|[参数协议](docs/SCHEMA.md)|
|布局自动质检|check_quality、结果.check_quality|[质检指南](docs/QUALITY.md)|
|简写、参数分组与预检|plot、settings、parameters、defaults、validate|[调用指南](docs/API.md) · [完整示例](examples/recipes/publication_line.py)|
|图后编辑、交点、避让|PlotResult、Figure|[编辑与坐标](docs/EDITING.md) · [避让](examples/recipes/scatter_regression.py)|
|物理排版、共享图例和色标|Layout|[版面参数](docs/LAYOUT.md) · [混排](examples/recipes/mixed_layout.py)|
|校正照片、记录步骤|Photo|[图像与组合](docs/IMAGING.md) · [原图对照](examples/recipes/image_comparison.py)|
|论文、海报和说明图组合|52 个组合示例|[按任务找脚本和成图](docs/RECIPES.md) · [草稿对照](examples/recipes/draft_preview.py)|

可在 [204 项离线图册](examples/gallery.html) 里按用途筛选。从 [精简索引](catalog/index.json) 读取示例路径，从 [详细方法卡](catalog.json) 查看 119 个绘图与辅助方法和 1 个背景工具。保留原来的 [Plotter 用法、安装和测试说明](docs/CLASSIC.md)。

## 先确定数据结构

以每行观测为单位，Q 表示数值，C 表示类别，T 表示时间。用变量个数缩小范围，再用观测结构和研究问题进一步筛选。同一张图可以有多种数据表示。重复测量的次数、类别的水平数、颜色、点大小等显示选项不计入变量数。用第三列数据控制点大小时，该列是第三个变量。

| 观测内容 | 代码 | 适用方法举例 |
| --- | --- | --- |
| 一列强度 | Q | 直方、核密度、经验分布 |
| 一列样本类别 | C | 每类的样本数 |
| 一列组别和一列强度 | CQ | 每组多个观测用雨云图，已汇总则用棒棒糖图 |
| 两列数值 | QQ | 看关系用散点，比较测量方法用一致性图，预测诊断用残差图 |
| 日期与一列测量 | TQ | 折线、滚动统计 |
| 年份、方向与篇数 | TCQ | 气泡矩阵、分组柱形 |
| 三个数值 | QQQ | 三组分、三维散点、网格曲面取决于结构 |
| 类别与多列数值 | CQQ+ | PCA 得分与载荷 |

```python
import pandas as pd
from plotforge import recommend, variables, CATALOG

print(recommend(n=2))                              # 全部双变量候选
print(recommend("QQ", structure="配对"))           # 配对测量或预测
print(recommend("QQ", purpose="一致性"))           # 单独筛出一致性图
df = pd.DataFrame({"编号":[1,2], "年份":[2024,2025], "方向":[1,2], "篇数":[12,20]})
roles = {"编号":None, "年份":"T", "方向":"C"}      # 排除 ID，声明整数列的真实含义
print(variables(df, roles=roles))
print(recommend(df, roles=roles, structure="汇总"))
print([(r.method, r.meaning) for r in CATALOG if r.purpose=="拟合"])
```

类型推断只依据列类型。日期时间默认 T，普通数值默认 Q，布尔、字符串等默认 C。不能自动判断两个测量是否配对、各列是否同一整体的组分，需选择 structure 或 purpose。查询只返回候选方法名，不会擅自汇总、重排或拟合。各方法所需的宽表、列向量、矩阵以及单位见对应示例。


模型选图时先分清入口。用 `pf.search("气泡图", kind="plot")` 查可直接传给 `pf.plot` 的名称，用 `pf.search("断轴", kind="example")` 找参考脚本。按领域浏览可用 `pf.search(group="矩阵")`。混合搜索后检查 `pf.example_info(name)["plot_method"]`，只有返回方法名时才交给 `pf.plot`。详见[检索与预检](docs/API.md)。

矩阵图可用 `search(variables="M")`。图片、自由说明图、三维场景示例分别用 I、G、S 查找。组合图的列数随内容变化，不参与 Q/C/T 过滤。

## 维护

图型按用途放在 charts，数据协议在 data，通用样式在 styles，编辑与返回对象在 core，标注在 annotations，布局在 layouts，说明图和照片在 drawing。检索同义词和示例分组集中在 [catalog/terms.py](catalog/terms.py)。新增图型或组合示例后，从源码父目录运行 `python3 -m plotforge.catalog.build` 刷新索引和图册，再运行 `python3 -m pytest -q plotforge/tests`。

[25 个期刊图表的 Python 案例对照](docs/JOURNAL_CASES.md) · [网络与矩阵等参数](PARAMETERS.md) · [离线图册](examples/gallery.html)

## 模型友好错误与可复现性
`pf.diagnose` 可直接读取结构化报错；`pf.validate` 仍保持 True / 抛异常。外部示例先通过 `pf.example_info` 检查资源，避免假设存在私有地图目录。标准直角坐标科研示例统一四边框、刻度朝内；journal_inward 是推荐主题。journal_outward 仍作为明确选择时的兼容主题，不用于默认示例。极坐标、地图、自由绘图和断轴等保留专用结构。详情见 [API](docs/API.md)。

## 科研专项与自由绘图扩展
面向实际科研作图，支持预先计算的结果、清楚的科学约定和自包含示例。扩展维持现有 `Plotter`、`pf.plot`、`Drawing`、统一样式、结构化参数协议与离线图册；不引入整套复杂建模框架。
- [材料、色度、地层与晶体](docs/MATERIALS_ADVANCED.md)
- [统计与模型评价](docs/STATISTICAL_ADVANCED.md)
- [空间、风场与三维数据](docs/SPATIAL_ADVANCED.md)
- [自由绘图、光路与电路组件](docs/DRAWING_ADVANCED.md)

### 通用轻量叠图
统一使用 `pf.plot(..., overlays=[...])` 或 `r.add(kind, **kwargs)` 追加曲线、散点、区间、形状、图片、插图。网络可独立指定每条边的颜色和线型。查 `pf.overlay_schema()` 或[完整叠图说明](docs/OVERLAYS.md)。

字体默认统一：中文宋体，英文/数字/公式 Times New Roman；预览、导出与后加标注均适用。自定义 Matplotlib 组合使用 pf.font_context() 和 pf.apply_fonts(fig)，参见[字体规范](docs/STYLES.md)。

**专业机制插画、文字交叠诊断与视觉审阅**：[实例流程与参数](docs/MECHANISM_REVIEW.md) · [效果](examples/images/interface_mechanism_review.png)。
