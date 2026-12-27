# 命名编辑与坐标

PlotResult、Figure、Layout 和 Drawing 通过 register(name, artist) 保存单个图元引用。名称在对象内唯一。elements 可查当前命名表。update 调用原生 set，属性取决于图元类型。remove 同时从图和表中移除。move(dx, dy, unit="data") 按图元原坐标平移，亦可用 pt、mm、pixel 偏移。平移只改变显示位置，不修改底层观测值，拟合和求交仍使用原始数据。

```python
import plotforge as pf
r = pf.line([1,2,3], [1,3,2])
r.register("signal", r.axes[0].lines[0])
r.add_text(text="峰值", anchor="signal.max", offset=(0,14), name="note")
r.move("note", dx=2, unit="mm")
r.add_arrow((1.5,2.9), (1.95,3), curvature=.15)
r.set_axes(ylim=(0,4))
r.save("signal.svg")
```

## 坐标速查

|coordinates|原点及换算|
|---|---|
|data|二维数据轴或自由画布局部坐标|
|axes、figure|左下为 0,0，右上为 1,1|
|mm、pt 或 points|画布左下为原点，25.4 mm 等于 72 pt|
|pixel 或 pixels|当前画布显示像素，随输出 DPI 改变相对位置|
|mixed、mixed_y|分别使用数据横坐标与轴内纵坐标、轴内横坐标与数据纵坐标|
|图片与表面|用 layer.point、layer.pixel、layer.uv 在原图、画布、表面之间转换，见 [图片](IMAGING.md)|
|世界坐标|已有三维结果用 project，见 [三维渲染](RENDERING.md)|

## 操作顺序

- 先完成图层与子图创建，再 set_axes、set_background、set_legend 或 preview。Figure 首次装饰后不重复插入背景和参考线。set_background(None) 移除库绘制的二维渐变。
- add_circle 默认数据半径，横纵比例不等时显示椭圆。mode="points" 始终为正圆，半径单位 pt，修改直径用 markersize。add_text 支持 anchor="名称.min" 或 ".max"，在添加时读取已注册曲线的极值，offset 为 pt。复合标注请用 mark(Bracket(...)) 并分别注册返回的图元。
- crossings("A", "B") 或 crossings("A", 0.5) 以严格递增的有限数值横坐标作线性插值，重叠区段只返回采样节点。add_fit_label 对已注册 Line2D 的原始点计算普通最小二乘直线与 Pearson r，不自动过滤异常值。
- add_inset(xlim, ylim, bounds=(左,下,宽,高)) 复制可见数据折线并返回子轴。其他图层可在返回轴上单独绘制。
- avoid_overlap(labels, step=5, max_iterations=30) 在最终布局上对传入文本依次尝试有限个位置。step 单位 pt，keep_inside 限制边界，avoid_data 抽样检查数据点，不保证避开全部线段。返回未解决标签，建议手动调整。
- preview(dpi=100) 返回 Pillow 图像，提供路径则保存预览。正式导出调用 save。重复写同名图会自动编号。

[科研标注](ANNOTATIONS.md) · [交点](../examples/recipes/multiple_curves.py) · [拟合与避让](../examples/recipes/scatter_regression.py) · [放大图](../examples/recipes/local_zoom.py)

通用 `r.add(kind, **kwargs)` 可添加轻量数据层、图片、插图及任意标注对象。支持保存前声明式添加，见[统一叠图](OVERLAYS.md)。
