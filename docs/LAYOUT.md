# 精确排版

规则网格且需要自动计算边距时选 Figure。指定成品尺寸、跨行列或自由定位时选 Layout。Layout 继承 Figure 的叠图方法。

```python
import plotforge as pf
f = pf.Layout(2, 2, width=180, height=120, margin=(16,14,6,6), gap=(14,14),
              widths=(2,1), heights=(1,1), style=pf.theme("journal"))
a = f.panel(0,0,rowspan=2)
b = f.panel(0,1)
c = f.panel(1,1,sharex=b)
for ax in (a,b,c):
    ax.plot([0,1,2], [2,1,3], color="#226580", lw=1.5)
f.label_all()
f.save("panels.pdf")
f.close()
```

- unit 可选 mm、cm、in，默认 mm。width、height 决定最终外框，优先于主题尺寸。margin 顺序为左、下、右、上，gap 为横、纵，也可传单值。间距按轴框计算，需要为文字、图例和刻度留白。widths、heights 为正的相对权重。
- panel 网格从左上 0,0 开始，rowspan、colspan 默认 1。bounds=(左,下,宽,高) 从画布左下起算，允许重叠或嵌套。sharex、sharey 传已创建的轴。label_all 按创建顺序编号，position 是轴内比例。
- shared_legend 对重复标签去重。shared_colorbar(artist, bounds) 需要各图统一数值范围及色图，bounds 同画布单位。默认 save(tight=False) 保持物理尺寸。
- place(source,row,col,dpi=180) 保持比例放入原图、Pillow、数组或可预览对象。嵌入 SVG 需要可选依赖 `python3 -m pip install './plotforge[svg]'`，按给定 DPI 栅格化。需要保留可编辑矢量路径时直接在 panel 返回的轴上绘图。照片、三维成图始终为位图。

[壁画对照](../examples/recipes/mixed_layout.py) 将同一对象的二维投影与三维渲染并排放置。二维图优先读取 SVG，缺少 resvg-py 时读取配套 PNG。三维图直接使用预渲染的 PNG。

[共享图例](../examples/recipes/multi_panel.py) · [共享色标](../examples/recipes/shared_scale.py) · [图像混排](../examples/recipes/mixed_layout.py)
