# 检索、输入和参数分组

1. `search("带误差带的多组折线图")` 查方法和组合示例。优先匹配完整名称、图名和同义词，也按中文连续双字和英文单词查找相近候选。首次使用才读取 [精简索引](../catalog/index.json)。
2. `search("趋势", variables=["X","Y"])` 或 `recommend("QQ", purpose="趋势")` 限定数据图。X、Y、Z、U、V 视为数值，group 为分类，time 为时间。必须声明的整数年份、编码等见 [数据入口](DATA.md)。M 表示矩阵几何，I、G、S 分别检索图像、说明图、三维场景示例。
3. `example_paths("error_band")` 返回 example 和 preview 两条绝对路径。组合示例名用于查脚本，不直接传给 plot。
4. `describe("line")` 返回完整方法卡。parameters 返回 signature、arguments、options、notes、aliases、style、config。notes 摘取示例参数行注释，options 收录已声明或源码直接读取的附加选项，底层第三方库的透传参数不穷举。defaults 返回真实 Python 默认值，含函数时不可直接转 JSON。
5. `validate("step", [1,2], [3,5])` 成功返回 True，失败抛出 TypeError 或 ValueError 等异常。检查签名、列引用、常见长度、坐标范围条件和部分样式约束，不执行统计、拟合、文件读取或底层绘图。统计条件、外部资源和第三方透传参数在正式调用时确认。

## 模型如何选入口

```python
import plotforge as pf

methods = pf.search("相关性热图", kind="plot", group="矩阵")
if methods:
    print(pf.schema(methods[0], compact=True))
scripts = pf.search("断轴", kind="example", group="布局")
if scripts:
    print(pf.example_paths(scripts[0]))
```

- `kind="plot"` 只查可传给 `pf.plot` 的方法，包括可能仅返回统计量的计算方法。`kind="tool"` 查已有坐标轴上的辅助工具。`kind="example"` 查示例脚本。省略时混合检索。
- `group` 精确匹配图册中的中文分类，例如「分布」「关系」「说明图」。`variables=["group","x"]` 中的 group 才表示分类变量。Q/C/T 数据约束会限定为数据方法。
- `pf.example_info(name)` 返回 kind、group 和 plot_method。后者为 None 时用 example 路径读脚本。完整方法名能区分 `plot_panels` 与布局脚本 `panels`。
- 模糊搜索可能只命中部分词。先核对方法说明、输入形状和统计口径，找不到时可放宽筛选或转用 Figure、Drawing。新增检索词与分组见 [terms.py](../catalog/terms.py)。

## 模型自动修复循环
`pf.diagnose(method, *args, config=..., style=..., **kwargs)` 不创建图、不拟合，返回可 JSON 序列化对象。成功 `ok=True`；失败 `ok=False`，`error` 包含 method / parameter / expected / actual / suggestion / message / error_type。不能可靠定位的底层错误使用 parameter=null，不猜测原因。继续保留 `pf.validate` 的 True / 抛异常接口；结构化异常 ParameterError 和 ParameterTypeError 仍是 ValueError、TypeError 的子类，可调用 as_dict()。

```python
report = pf.diagnose("polar_heatmap", [[1,2],[3,4]], colorbar_min=99)
if not report["ok"]:
    print(report["error"])
    print(pf.schema("polar_heatmap", compact=True))
```

遇到尺寸、颜色、图例等展示参数可依建议修正；真实数据缺失、样本配对、科学阈值或概率下溢须先确认研究口径，不可为了绘图成功而静默填充。外部数据案例用 `pf.example_info(name)` 核对 availability 与 resource_env。

## 调用约定

2.4 新增 `pf.schema(name, compact=True)` 与 `result.check_quality()`，见[参数协议](SCHEMA.md)、[质检指南](QUALITY.md)和[完整工作流示例](../examples/recipes/model_workflow.py)。


2.3.1 新增[统一参数名称](PARAMETER_NAMES.md)。使用 parameters 的 preferred 和 input_shapes 查支持的标准名称与数组维度；旧参数仍有效。confidence_level 始终传比例（如 .95）。相似语义才映射，冲突直接报错。

`plot("step", x, y, config=..., style=..., where="post")` 将图型名作为第一个位置参数，保留 method 给相关性或聚类算法。支持完整方法名或省去 plot_。line 和 scatter 有直接入口。单独的背景辅助工具仍用 Plotter.change_imshow。

|组|写法和单位|
|---|---|
|输入|按原方法传向量、data 表与列名、data_dic 字典等，不隐式汇总|
|config|主题名、Style 或 settings 的字典参数。preset 可指定基础主题或 Style|
|canvas|size 英寸、face 底色、gradient 渐变、angle 角度、opacity 透明度、palette 系列颜色|
|x、y、z|limits、step、scale、ticks、labels、formatter 等，limits 使用数据单位|
|frame、font、legend|刻度、网格、边框、字体和图例。长度及字号为 pt|
|marks、annotations|批量参考线与区间、任意标注对象序列|
|export|dpi、tight、padding、transparent 等。返回对象手工保存时以文件后缀决定格式|
|style|图型专用字典。折线优先 line_color、line_width、line_style、marker_size；散点优先 point_color、marker、point_area；柱图优先 bar_width。旧名称仍可用。其余沿用签名，重复指定会报错|
|附加图元|先创建图，再用 [编辑方法](EDITING.md) 添加插图、箭头、圈选或文字。共享色标见 [Layout](LAYOUT.md)|

```python
import plotforge as pf
cfg = pf.settings(preset="publication", canvas={"size": (7, 4)},
                  frame={"grid": False}, export={"dpi": 300})
r = pf.plot("step", [0, 1, 2], [1, 4, 3], config=cfg, style={"linewidth": 2})
print(r.axes, r.statistics)
```

settings 按字段合并并返回不可变 Style。use_style 返回原设置，可在 finally 里恢复。默认 thesis 沿用内刻度、宋体、Times New Roman 与 sage 渐变。publication 的 auto 根据主色选浅色背景，多曲线用低饱和度的冷暖过渡。可用 contrast_gradient("#984938") 直接生成双色序列。颜色选择是启发式的，仍需检查浅色数据的对比度。

plot 默认关闭弹窗并返回 PlotResult。figures 保存多图，figure、axes、编辑和 save 针对最后一幅图。只返回计算结果且无画布时请读取 statistics。原 Plotter 的 legacy 返回协议保留。详见 [兼容入口](CLASSIC.md) 和 [参数表](../PARAMETERS.md)。

期刊白底配色提供 journal_inward（四边框、内刻度，标准直角坐标科研图推荐）与 journal_outward（明确要求外刻度时使用），原有主题仍可选。极坐标、地图、断轴接缝、三维及无轴说明图遵循相应图型结构。

## 科研专项功能
所有新数据图使用统一的 `plot / schema / diagnose / validate / search` 入口；分别见 [材料与考古](MATERIALS_ADVANCED.md)、[统计与模型](STATISTICAL_ADVANCED.md)、[空间与场](SPATIAL_ADVANCED.md)。`Drawing` 组件见 [自由绘图扩展](DRAWING_ADVANCED.md)。

## 通用轻量叠图
`pf.plot(method, ..., overlays=[...])`、`pf.validate(..., overlays=...)`、`pf.diagnose(..., overlays=...)` 共享叠图结构。结果用 `r.add(kind, **kwargs)` 继续叠加。详情及限制见[叠图协议](OVERLAYS.md)；`pf.overlay_schema()` 提供结构化字段。

自定义 Matplotlib 组合：pf.font_families() 返回字体顺序，pf.font_context() 提供局部字体及 mathtext 设置，pf.apply_fonts(fig) 统一现有文本；优先使用 PlotForge 的 preview/save。详见[字体规范](STYLES.md)。
