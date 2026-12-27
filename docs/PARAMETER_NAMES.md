# 统一参数命名 (2.3.1)

优先使用下表的通用名称；`pf.parameters(method)["preferred"]` 给出该图型真实支持的名称（及对应原始参数）。`parameter_aliases` 在 describe 卡片中给出全部兼容形式。旧 Plotter 方法签名及既有代码保持不变：新别名也可直接传给 Plotter 绘图方法。只对语义、单位一致的参数建立别名，不强行统一不同含义的 size、width、color、alpha。

|推荐名称|常见旧名称|单位/含义|
|---|---|---|
|line_width|linewidth, lw|pt，主体线宽|
|line_style|linestyle, ls|线型|
|line_color|color、color_line（适用方法）|曲线色|
|point_color|color、color_dot（适用方法）|观测点颜色|
|marker|point_style|点形状|
|marker_size|markersize, ms, size（误差棒等）|pt，标记直径|
|point_area|point_size, s, size（散点类）|pt²，面积；不要用直径替代|
|size_values|size（气泡散点）|真实数据编码，不等同面积|
|max_point_area|max_area|pt²，气泡最大显示面积|
|color_values|hue（气泡/三维散点）|颜色编码数据|
|bar_width|width（柱形类）|数据坐标单位|
|colormap|cmap|数值色图|
|colorbar_label|bar_label（色条类）|量名与单位|
|colorbar_min / colorbar_max|vmin / vmax|色标值域|
|edge_color|edgecolor|主体边缘色|
|show_values|annotate/display_digit（矩阵类）|显示单元数据|
|confidence_level|confidence|统一比例 .95；旧 regression confidence=95 仍有效|
|figure_size|width_height|英寸宽高；优先使用 config.canvas.size|
|y_true / y_score|truth / scores（PR 图）|逐条真实标签/预测分数|

通用颜色系列、画布、轴、图例、边框、字体及导出统一走 `config=pf.settings(canvas=..., x=..., y=..., frame=..., font=..., legend=..., export=...)`。各图型依据数据含义保留自身专用参数。

## 范例

```python
pf.plot("line", x, y, line_width=2, marker_size=5)
pf.plot("errorbar", x, y, yerr=err, line_width=2, marker_size=5)
pf.plot("scatter", x, y, point_area=36)
pf.plot("regression", x, y, point_area=36, confidence_level=.95)
pf.plot("mean_ci", x, repeated_samples, confidence_level=.95, line_width=2)
pf.plot("bubble_matrix", matrix, colormap="coolwarm", max_point_area=390)
```

不同家族中保留实质差异：气泡大小为数据变量，而散点面积为显示尺寸；区间置信水平不是透明度；Layout 物理尺寸默认 mm，而 Drawing 逻辑坐标和 Scene 空间单位不同。矩阵 labels 不等同图例。请查单方法卡而不是猜测单位。

## 跨图层与说明图

`Figure.add_line`、`add_scatter`、`add_errorbar`、`add_bar` 等也接受相同名称，style 可传字典或原 Style 对象。Drawing.rect/oval/poly/path 统一支持 line_width、edge_color、fill_color；Drawing.line/arrow 支持 line_width、line_color；Drawing.text 与 Render.label 统一支持 font_size。ChartEdit.add_text 支持 font_size；add_arrow 支持 line_width、line_color；add_circle 支持 line_width、edge_color、fill_color。旧 lw、fill、edge、size 等仍有效。

```python
f = pf.Figure()
f.add_line([0,1], [1,3], line_width=2, line_color="navy")
f.add_scatter([0,1], [2,3], point_area=36)
d = pf.Drawing(400,300)
d.rect(10,10,100,60,fill_color="#cfbf9f",edge_color="navy",line_width=1)
d.arrow((10,95), (100,95), line_width=1.5, line_color="navy")
d.text(120,100,"样品",font_size=14)
```

## 期刊图例

[示例及参数用法](JOURNAL.md) 中 point_area、max_point_area 用 pt²，marker_size、line_width 用 pt。矩阵列名用 columns，颜色变量用 color_values，色带与标题用 colormap 和 colorbar_label。三元图沿用 point_area（旧名 size），柱宽用 bar_width。双纵轴新增 left_kind="line"，默认仍为 "bar"。

[网络、环形与期刊组图](JOURNAL_CASES.md) 使用 values 传矩阵或数值，groups 传分组。network 的 line_width 是最大边宽（pt），point_area 是节点面积（pt²）。polar_heatmap 的 gap 是开口角（度），别与 sankey 的无量纲间隔混用。

通用 `r.add(kind, **kwargs)` 沿用 line_width、line_style、line_color、point_area、point_color、bar_width、fill_color、edge_color、font_size 等字段。详细各图层的字段与坐标含义见[叠图协议](OVERLAYS.md)。逐边 `edge_styles` 中 line_width 为独立线宽 pt。
