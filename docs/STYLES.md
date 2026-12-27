# 主题和图层

theme(name, **overrides) 返回新的 Style，按组替换。默认 thesis 延用原有渐变、四边框和向内刻度；标准直角坐标示例使用此风格或 journal_inward。需要外刻度的期刊可显式选择 journal_outward。极坐标、三维、地图、断轴接缝及无坐标说明图按图型保留专用结构。不同期刊请按具体要求设置尺寸。英文字体 Times New Roman，中文用宋体，SVG 将文字转为轮廓，避免跨设备替换字体。

|name|用途|
|---|---|
|publication|自动浅色互补渐变，主体颜色来自第一条可见曲线、集合、色块或调色板|
|poster|16 × 10 英寸，标题 32 pt，自动渐变|
|illustration|clay 渐变，不开网格|
|monochrome|grayscale 的别名，固定颜色需自行设为灰阶|
|thesis|论文与日常科研图，默认 sage|
|presentation|12 × 6.75 英寸、放大字号、mist|
|journal|6 × 4 英寸白底|
|single_column、double_column|3.5 × 2.7、7.1 × 4 英寸|
|grayscale|灰阶系列调色板，单独指定的色标和图型固定色需另设|
|transparent|取消渐变，透明导出|
|minimal|无网格，取消顶部与右侧刻度|

## Figure 组合顺序

1. 通过 rows、cols 创建网格。widths、heights 控制相对比例，sharex、sharey 控制共享轴。size 为英寸。
2. 每个 add 方法可传 panel 序号或已有 Axes。图层 style 接受下表对象或它们的元组，显式关键字优先，其他参数传给对应 Matplotlib 方法。
3. 用 secondary 增加右轴或上轴，用 inset 添加局部放大，break_y 隐藏两段之间的区间。断轴两面板分别添加相同图层，不共享 y。
4. 调用 add 放置标注。save 以路径后缀决定格式，首次保存时统一装饰，最后调用 close。

|方法|style 与专用选项|
|---|---|
|add_line|LineStyle 的 color、linewidth、linestyle 与 MarkerStyle 的 marker、markersize、markerfacecolor|
|add_scatter|ScatterStyle 的 color、s 面积、marker、alpha，按数值映射时直接传 c 和 cmap|
|add_band|FillStyle 的 color 与 alpha，提供逐点 lower、upper|
|add_bar|BarStyle 的 color 与 width|
|add_errorbar|ErrorbarStyle 的 capsize、ecolor、fmt，误差另传 xerr 或 yerr|
|add_fit|FitStyle 线型，degree 阶数、samples 采样数，返回曲线与降幂系数|
|add_colorbar|ColorbarStyle 的 label、shrink、pad，传可映射颜色的图元|
|add_hline、add_vline|常量参考线，传 y 或 x|
|add_circle、add_text|快捷标注，参数见标注手册|

[组合图层](../examples/layouts/layers.py) · [连续色标](../examples/layouts/axes.py) · [双纵轴](../examples/plot_dual_axis.py) · [局部放大](../examples/layouts/panels.py) · [断轴](../examples/layouts/broken.py)

共用横轴、左右单位不同可用 `pf.plot("dual_axis", x, left, right, left_kind="line", right_limits=(0, 100))`。左轴默认柱形，右轴为折线。断轴示例的两个区间共用横轴和相同的误差棒数据。

延伸阅读见 [LAYOUT](LAYOUT.md) 与 [组合示例](RECIPES.md)。

## 字体规范（所有绘图入口默认）

- 中文使用宋体（SimSun / Songti SC），英文、数字、希腊字母及数学式使用 Times New Roman；保留原字号、字重、旋转和颜色。不依赖操作系统默认无衬线字体。缺少指定字体时明确报错，而不是悄悄换成其他字族。
- macOS Songti.ttc 常规与粗体使用系统字库中的真实字面，而不是误用第一张 Black 字面；仅在 Matplotlib 本地缓存注册需要的字面，不随包分发字体。可用 pf.font_families() 查询实际家族。
- 化学式 Unicode 上下标如 Pb₃O₄、Cu²⁺ 由真实 Times New Roman 字形缩小并基线移位；同一标签可混排中文，不要求手写 LaTeX。现有数学公式使用 Times New Roman mathtext；中文建议放在数学定界符之外。原始标签字符串与数据不改。
- PlotResult、Figure、Layout、Drawing、三维 Render、标注、图例、色条、插图与导出统一使用这一规范。在原图绘完后添加原生 Matplotlib Text 也会在 PlotForge 的 preview/save 中重新施加字体规范。已有图片内的像素文字不会被修改。
- 对完全自定义的 Matplotlib 组合图，使用同一入口，避免直接设置其他字体族：

~~~python
import plotforge as pf
import matplotlib.pyplot as plt

with pf.font_context():
    fig, ax = plt.subplots()
    ax.text(.5, .5, "中文 Pb₃O₄ / Cu²⁺", ha="center")
    pf.apply_fonts(fig)
    fig.savefig("mixed.pdf")
~~~

[中英混排与公式示例](../examples/recipes/font_typography.py)。PDF 内嵌字体，SVG 默认文字转路径，因此跨电脑打开不依赖目标电脑同名字体。
