# 通用轻量叠图

适用于产生 Matplotlib 图形的 PlotForge 方法及 Figure / Layout。新增轻量图元不必为每种主图重新实现绘图逻辑。原有 Style.annotations、Figure.add_line、PlotResult.annotate、Drawing.add 等接口照常可用。

## 两种等价方式

```python
import plotforge as pf
layers = [
    {"kind":"line", "x":[1,2,3], "y":[2,4,3],
     "line_style":"--", "line_width":1.5, "line_color":"#ac7869", "name":"reference"},
    {"kind":"circle", "center":[2,4], "radius":7, "mode":"points",
     "line_width":1.3, "edge_color":"#496e79"},
]
assert pf.diagnose("scatter", [1,2,3,4], [1,4,3,2], overlays=layers)["ok"]
r = pf.plot("scatter", [1,2,3,4], [1,4,3,2], overlays=layers)
r.add("arrow", start=(3.1,4), end=(2,4), line_color="#40575c")
r.add("text", position=(3.1,4), text="Peak", font_size=12)
r.update("reference", linewidth=2)  # 命名图元用原生 Artist.set 属性
r.save("comparison.png")
```

- `overlays=[...]` 是 `pf.plot`、`pf.line`、`pf.scatter`、`pf.validate`、`pf.diagnose` 的通用关键字，也可通过 `Plotter(overlays=...)` 设置。一次绘图产生多个画布时，同一叠图配置分别应用于每张图，返回结果的命名表对应最后一张。自动保存时图层在保存之前添加，不会因重复预览、导出重复叠加。
- `r.add(kind, **kwargs)` 或 `r.add({"kind":kind,...})` 返回新增 Artist / 容器；`r.add(mark1, mark2)` 保持 Figure.add 的列表返回约定。单个独立图元可指定唯一 name，随后 update/remove/move。柱组、复合尺寸与角度标注返回多个图元，不给整体指定 name。
- `pf.overlay_schema()` 提供所有图层类型及必填/可选字段；每个 `pf.schema(method)` 有通用 overlay_api 指引。预检检查图层类型、数据形状、颜色、尺寸、坐标系、线型；实际轴编号及后端兼容性在绘制时检查。错误含 `overlays[i].参数名` 或 `add.参数名`。不猜测缺失数据。
- 默认不扩展主图坐标轴范围；想扩展时给数据型 line/scatter/bar/band 明确传 `autoscale=True`。各叠加序列自身 x/y 需配对等长，但不必与主图或其他序列相同。主图固定 limits 设置仍优先。叠图不触发主图统计或拟合。
- `coordinates="data"` 为实际坐标轴单位（地图为**已经投影后的轴坐标**，不是自动进行 CRS 转换的经纬度）；`axes`、`figure` 从左下 (0,0) 到右上 (1,1)，适合不随数据变动的说明。还支持 mixed、mixed_y、mm、pt、points、pixels。3D 图限定二维 axes/figure 层，真正 XYZ 数据请使用三维绘图方法。panel 从 0 开始，跳过色条；不可绘图的纯计算方法不接收叠图。
- 数据图默认 clip=True；自由标注按照既有 Mark 默认 clip=False，可明确指定。zorder 越大越靠前；alpha 0–1。用合适的边框留白，不自动移动原科学数据。需更新图例时调用 r.set_legend(...)。

## 图层类型

|kind|主要输入|用途|
|---|---|---|
|line|x, y|任意折/曲线采样；line_color/line_width/line_style、marker/marker_size|
|hline / vline|y / x|横向或纵向参考线；span=(0,1) 表示全轴，可调整比例|
|segment|start, end|任意两点直线；line 也接受 start/end 作为兼容写法|
|scatter|x, y|point_area 是 pt²；point_color/edge_color/marker|
|bar|x, y|bar_width 是横轴单位；fill_color/edge_color|
|band|x, lower, upper|区间带；不自行计算置信区间|
|image|source, bounds|路径、PIL 图像或数组；bounds=[左,下,宽,高]，默认 axes|
|inset|bounds, overlays|独立小图，内部数据型图层默认自动范围；可设 xlim/ylim/title；不递归嵌套|
|text|position, text|font_size、color、ha、va|
|arrow / connector|start, end|箭头、跨轴连接；connector 指定 target|
|circle / rectangle / ellipse / arc|参考 schema|圈选与图形；radius=pt 须 mode="points"|
|polygon / curve / sector|参考 schema|自由轮廓、贝塞尔曲线、扇形|
|dimension / bracket / angle|参考 schema|尺寸、括号、角度（复合图元）|

## 边的独立样式

```python
r = pf.plot("network", [[0,1,1],[1,0,0],[1,0,0]], labels=["A","B","C"],
            circular=True, edge_styles=[
    {"source":"A","target":"B","line_style":"-","line_color":"#598a8c"},
    {"source":0,"target":2,"line_style":"--","line_color":"#b77b66","line_width":2},
])
```

source/target 是从零开始的节点序号或唯一字符串标签；无向边按矩阵索引唯一，不能反向重复。只覆盖已有的非零边，不改变矩阵、正负权重或阈值；阈值过滤仍生效。line_width 为 pt 的明确覆盖，不是权重。支持普通网络和圆周弧线，未指定样式的边保持原有默认。

[曲线、点、区间与柱形插图](../examples/recipes/lightweight_overlays.py) ·
[热图、图片与几何图形](../examples/recipes/overlay_image_marks.py) ·
[网络边样式](../examples/recipes/network_edge_styles.py) ·
[标注坐标](ANNOTATIONS.md) · [命名编辑](EDITING.md)

叠图文字、插图坐标、图例在预览及导出时统一采用中文宋体、英文/数字 Times New Roman；如直接用 Matplotlib 自定义图层，请使用 pf.font_context() / pf.apply_fonts(fig)。
