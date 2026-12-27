# 自由标注

在 Style(annotations=(... ,)) 中声明，或使用 Figure.add、Drawing.add、PlotResult.annotate。示例见 [数据图](../examples/annotations/marks.py)、[跨面板](../examples/layouts/panels.py)、[自由路径](../examples/drawing/freeform.py)。

## 定位

|coordinates|横向和纵向单位|
|---|---|
|data|原始数据坐标，默认|
|axes|所选面板的相对坐标，左下 (0,0)，右上 (1,1)|
|figure|整幅图的相对坐标|
|points|相对画布左下，72 pt 为一英寸|
|pixels|当前渲染像素，改变 dpi 后位置可能不同|
|mixed、mixed_y|数据 x 与轴内 y，或轴内 x 与数据 y|
|("axes","data")|分别指定 x、y 的坐标系|

panel 从 0 开始，按创建顺序排除色条，内嵌轴附在主轴之后。三维坐标轴仅支持二维覆盖标注，使用 axes 或 figure。颜色用 color，透明度 alpha 取 0 到 1，zorder 越大越靠上，clip=True 限制在坐标轴内。线宽 linewidth 用 pt，linestyle 可选 -、--、:、-.。形状额外支持 facecolor、edgecolor、fill 和 hatch。固定尺寸的 Circle 用实线标记，不支持纹理。

|对象|定位与专用参数|
|---|---|
|Text|position、text；fontsize、fontweight、rotation、ha、va、linespacing，offset 用 pt，bbox 传文本框字典|
|Line|start、end 两端点，水平线可用 mixed_y|
|Arrow|两端点，arrowstyle 可选 ->、<-> 或 -\|>，curvature 控制弯曲，size 与 shrink 控制箭头及端部留白|
|Connector|从 panel 到 target，target_coordinates 指定终点坐标系|
|Rectangle|origin 左下，width、height，可选圆角 radius；可配合混合坐标画色带|
|Circle|center、radius，mode="data" 随所在坐标系，mode="points" 固定物理半径|
|Ellipse、Arc|center、width、height、angle，弧线另设 theta1、theta2，角度为度|
|Polygon|vertices 顶点列表，closed 控制闭合|
|Curve|vertices、codes，编码 1 移动，2 直线，3 二次曲线，4 三次曲线，79 闭合|
|Sector|center、radius、start、end，可选环宽 width|
|Dimension|start、end、label，双向尺寸线；offset 调整文字|
|Bracket|两端和 label，height 为括号高度，显著性文字由调用者提供|
|Angle|center、radius、start、end，逆时针以度计，label 可覆盖数值|

Marks 仍可批量设置同风格的参考线、色带和注释。独立对象适合每个元素具有不同颜色和坐标系的情况。

延伸阅读见 [EDITING](EDITING.md) 与 [组合示例](RECIPES.md)。

所有文字默认中英分字体：宋体与 Times New Roman。化学式可直接写 Unicode 上下标，例如 Pb₃O₄、Cu²⁺；既有字体规范也应用于新加标注。见[字体规范](STYLES.md)。
