# Drawing 自由绘制

[材料剖面](../examples/drawing/section.py) · [立体样块](../examples/drawing/blocks.py) · [完整流程](../examples/drawing/process.py) · [自由路径](../examples/drawing/freeform.py) · [分支流程](../examples/drawing/flow.py)

Drawing(width, height, units_per_inch=100, face="white", gradient=None, seed=26) 使用左下原点，画布保持等比例。纯矢量图建议保留 gradient=None，启用渐变将增加栅格背景。seed 控制同一画布内颗粒随机序列。逻辑宽度除以 units_per_inch 得到英寸，字号和线宽以 pt 计。

```python
from plotforge import Drawing, Layer
from plotforge.drawing import block, brush
from plotforge.annotations import Dimension

d = Drawing(560, 330)
with d.group("样块", origin=(160, 66), scale=1.15):
    block(d, (0, 0), [
        Layer("基材", 55, "#c5a07c", "grain"),
        Layer("涂层", 12, "#235e88", "crystal"),
    ], gap=8)
    brush(d, (60, 110), angle=32)
d.add(Dimension((160, 32), (404, 32), "投影宽度"))
d.save("sample.svg", transparent=True)
```

## 图片裁剪与表面贴图

**普通图片用 `d.image`，贴到样块顶面用 `d.surface_image`。** [平面与四角示例](../examples/drawing/image.py) · [样块与放大窗示例](../examples/drawing/surface_image.py)

在包的父目录运行以下命令，去掉图片路径即可使用内置的合成纹理。去掉 `--labels` 可以单独导出透明背景样块。默认保存至 examples/images，重名自动编号。

```bash
python3 plotforge/examples/drawing/surface_image.py "photo.jpg" --labels --out "figures"
```

![贴图样块](../examples/images/surface_image.png)

```python
from plotforge import Drawing, Layer
from plotforge.drawing import block

d = Drawing(870, 565)
faces = block(d, (277, 40), [
    Layer("地仗层", 90, "#b99a77", "grain"),
    Layer("白灰层", 22, "#fff1d2"),
    Layer("颜料层", 9, "#854b34"),
], width=539, depth=224, slope=.31, rise=.86, top_texture=False, shadow=False)
layer = d.surface_image("photo.jpg", faces[-1][2],
                        crop=(.01, .045, .99, .945), units="relative",
                        fit="cover", align=(.5, .15))
d.arrow((210, 506), layer.uv(.4, .26), color="#204951")
d.save("surface.png", dpi=300, transparent=True)
```

`block` 各层按从下至上返回，每层依次为左侧、右侧和顶面。传入 `faces[-1][2]` 会自动读取最上层顶面的角点和分组变换。在重新绘制时调节 `slope`、`rise` 即可改变视角。中间层或侧面贴图时应留意绘制顺序，后贴的图默认覆盖之前的图层。可用 `zorder=face.get_zorder()+0.1` 放在对应面之上、后续层之下。

也可将任意凸四边形传给 `face`。按原照片的**左上、右上、右下、左下**依次给出它们在当前画布或分组上的位置。若目标是梯形，自动使用四点透视变换。单张照片只能贴合平面，无法推断物体背面、曲面或光源。

```python
d = Drawing(720, 340)
d.image("photo.jpg", 25, 70, 200, 200, mask="circle", fit="cover")
quad = [(335, 290), (625, 255), (685, 45), (270, 95)]
d.surface_image("photo.jpg", quad, aspect=1.5, fit="cover")
d.save("perspective.pdf")
```

![平面裁剪与四角透视](../examples/images/image.png)

|参数或返回值|含义|
|---|---|
|source|文件路径、可读二进制流、Pillow 图片或 uint8 灰度、RGB、RGBA 数组。读取时按 EXIF 方向校正，原文件保持不变。适合显示用照片，高位深定量数据应先自行设置强度映射|
|image 的 x、y、w、h、angle|画布左下角起算。x、y 定位图片框左下。省略一个尺寸时按裁剪后比例推算，两个都省略则一像素占一单位。angle 默认为 0，绕框中心逆时针旋转，单位度|
|surface_image 的 face、aspect|传入 block 的面或四个点。aspect 是投影前真实宽度除以深度。缺省时样块顶面按正交投影估算，其他面按投影对边均长比估算。准确比例已知时建议显式传值|
|crop、units|先按原图左上起算的 (左, 上, 右, 下) 截取。默认整幅。px 以像素边界为准，右、下边界不包含在内。relative 用 0 到 1 的比例。小数边界向外取整，空框或越界报错|
|fit、align|image 默认 contain 保留整个选区，空白透明。surface_image 默认 cover 等比铺满，超出部分裁掉。stretch 强制拉伸。align 默认 (0.5, 0.5) 居中，(0, 0) 靠左上，(1, 1) 靠右下|
|mask|默认 rect。circle 取内切圆，ellipse 取椭圆。自定义多边形用目标面左上起算的比例顶点，如 [(0,0), (1,0), (0.5,1)]。遮罩随目标面一起投影|
|flip_x、flip_y、alpha、zorder|默认不镜像，True 左右或上下翻转。alpha 范围 0 到 1，默认 1，保留原图透明通道。zorder 默认按绘制顺序递增|
|resolution、interpolation|每画布单位预采样像素数，默认 3。建议按导出 dpi 除以 units_per_inch 设置，单张包围盒不超过 3600 万像素、每边不超过 65535。照片用默认 bicubic，分类色块用 nearest，也支持 bilinear|
|ImageLayer.point(x, y)|输入校正方向后、裁剪前的原图像素边界坐标。返回画布全局坐标，适合退出 group 后添加标注。投影会对选区外的点外推，标注前须确认原像素可见|
|ImageLayer.uv(u, v)、corners、artist|uv 按目标面比例定位，左上 (0, 0)，右下 (1, 1)。corners 给出全局四角。artist 是 Matplotlib 图片对象，可调透明度或可见性|

PNG 可设透明背景。SVG 和 PDF 保留文字或轮廓的矢量性质，贴图以内嵌位图保存。遮罩用于排版，不能用于隐去敏感内容，需永久去除的图像区域请先用 crop 截掉。

## 画布方法

新旧名字均支持：line_width/lw、edge_color/edge、fill_color/fill、font_size/size，详见[统一参数名称](PARAMETER_NAMES.md)。

|方法|参数与用法|
|---|---|
|group(name, origin, scale, angle)|用 with 创建局部坐标，先缩放、旋转再平移。字号、线宽、文字朝向独立。visible(name, False) 隐藏组|
|rect、oval|x、y 为矩形左下或椭圆中心，w、h 为宽高，fill、edge、lw 为填色、描边和线宽，rect 的 r 控制圆角|
|poly、path|points 顶点，path 增加 codes，见标注手册|
|line、arrow|端点 a、b，color、lw，箭头可传 curvature、size、arrowstyle|
|text|x、y、text、size、color，默认居中，可传 ha、va、offset|
|shadow|中心 x、y，宽高 w、h，opacity 为近似强度|
|grains|clip 为已画图形，count 为包围盒采样数，colors 为色表，size 为半径区间，facets 开启晶面，alpha 控制透明度。须在同一局部变换下调用|
|add|放入标注对象。默认按绘制顺序叠放，特殊层级可手动指定 zorder|
|save|扩展名决定格式，dpi 控制位图精度，transparent 透明背景，tight 自动裁边，padding 为裁边后留白|

## 材料与部件

所有组件的第一个参数均为 Drawing。材料厚度和透视为示意值，需按实际数据设定比例。示意放大窗重新采样颗粒，不能作为实测显微图。

- Layer(label, thickness, color, texture, code, density) 声明层名、厚度、色值、纹理、编号与密度。纹理可用 solid、brick、hatch、fibers、grain、crystal、pores。
- section 的 origin 指左下角，layers 按从左到右排列，vertical=False 切换为自下而上。length 为剖面长度，gap 为层间距离，spacing 控制纹理间距，labels 控制编号。返回各层轮廓。
- block 的 origin 为最前下角。width 和 depth 为两个斜边在水平方向的投影长度，slope 和 rise 为对应斜率，gap 用于分解视图，shadow、top_texture 分别控制投影和顶面纹理。每层返回左面、右面和顶面。
- dish 使用 center、width、ratio、depth 调整浅皿，colors、count、size 设置颗粒。mineral 用 width、colors、vein 修改断面与脉络。lens 通过 center、radius、source 放置放大窗和连接线。
- mortar、sieve 以 center 和 scale 定位，pestle 开关研杵，pitch 设置网距。bottle 以底部中心 origin 定位，level 为液位比例，liquid 为液体颜色。brush 以 tip 为旋转中心，angle 设置方向，paint 设置蘸色。
- node 用 center、label、width、height、face、edge、size、radius 设置流程节点。箭头通过 d.arrow 单独布置。
- [完整制样流程](../examples/drawing/process.py) 包含原矿、研磨、分离与调胶，用原矿截面观察共生与包裹关系，统一研磨与筛分条件，在相同粒级富集，调胶时控制介质与膜厚。组件源码见 [panels.py](../drawing/panels.py)。
- [探方布点](../examples/drawing/sampling_grid.py) 用同一倍率绘制网格、坐标与比例尺。[地层柱状图](../examples/drawing/stratigraphy.py) 让岩芯和粒度曲线共享向下增加的深度。
- [反射光路](../examples/drawing/reflectance.py) 用局部坐标绘制入射角。[颗粒分级](../examples/drawing/particle_analysis.py) 从已知模拟椭圆计算等效直径，未对真实照片进行自动识别。

延伸阅读见 [IMAGING](IMAGING.md) 与 [组合示例](RECIPES.md)。

## 组件扩展
更多组件及其准确参数、局部/全局坐标约定和示例，见 [自由绘图扩展](DRAWING_ADVANCED.md)。

## 机制插画与最终渲染复核

[机制插画与审阅](MECHANISM_REVIEW.md) 展示可组合的柔和光照矢量球、胶结纤维、湿润通道及显式曲线箭头。全部与 Drawing 兼容；程序不模拟实际化学反应。
