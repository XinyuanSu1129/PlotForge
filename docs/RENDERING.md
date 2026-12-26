# 三维说明图

从 `plotforge.rendering` 导入所需部件。已有照片贴平面且无需光影时，直接用 [Drawing.surface_image](DRAWING.md#图片裁剪与表面贴图)。需要表面粗糙度、阴影或折射时，使用这里的 Scene。

```python
from plotforge.rendering import Scene, box

result = Scene().add(box((4, 2, 1), center=(0, 0, .5), bevel=.05)).render()
result.save("sample.png")
```

[二维样块](../examples/drawing/mural_2d.py) · [三维样块](../examples/rendering/mural_3d.py) · [无标注成图](../examples/images/mural_3d_clean.png) · [三维标注成图](../examples/images/mural_3d.png)

![分层样块](../examples/images/mural_3d.png)

在 plotforge 的父目录运行。以下两个脚本都接受本地照片路径，都各自输出一组带标注和一组无标注的 PNG、SVG 和 PDF。省略照片使用合成层纹。选区和层厚在示例代码中修改，按需选择 `--out`。二维示例的参数在同目录 surface_image.py 中。

```bash
python3 plotforge/examples/drawing/mural_2d.py "photo.jpg" --out figures
python3 plotforge/examples/rendering/mural_3d.py "photo.jpg" --out figures
python3 plotforge/examples/rendering/mural_3d.py "photo.jpg" --final --blend figures/sample.blend --out figures
```

## 示例索引

|任务|可运行示例|查看结果|
|---|---|---|
|长方体、球、圆台、布尔开孔、真实空间距离|[solid_3d](../examples/rendering/solid_3d.py)|[样图](../examples/images/solid_3d.png)|
|函数曲面、任意面片、太阳光|[surface_3d](../examples/rendering/surface_3d.py)|[样图](../examples/images/surface_3d.png)|
|粗糙表面、金属、玻璃、三点布光|[material_3d](../examples/rendering/material_3d.py)|[样图](../examples/images/material_3d.png)|
|旋转体、聚光灯、点光源、透视、景深|[optics_3d](../examples/rendering/optics_3d.py)|[样图](../examples/images/optics_3d.png)|
|颗粒堆积与浅皿|[powder_3d](../examples/rendering/powder_3d.py)|[样图](../examples/images/powder_3d.png)|
|研钵、研杵与筛网|[tools_3d](../examples/rendering/tools_3d.py)|[样图](../examples/images/tools_3d.png)|
|瓶、毛笔、分层与分解图|[coating_3d](../examples/rendering/coating_3d.py)|[样图](../examples/images/coating_3d.png)|
|照片定位、表面纹理、放大窗与引线|[mural_3d](../examples/rendering/mural_3d.py)|[样图](../examples/images/mural_3d.png)|

## 运行方式

普通绘图、定义几何、设置相机与放置部件均不启动 Blender。调用 render 时单独启动一次后台 Cycles CPU 渲染，进程结束后释放渲染资源。可反复改标注、另存格式，只有更改相机、材质、物体或灯光后才需重新调用 render。避免在循环中为每一种输出格式创建场景。

本机源码旁已设独立的 `.plotforge_render`。迁移到其他机器时，可用 Blender 可执行文件，或独立安装 bpy。查找顺序如下。

1. `PLOTFORGE_BLENDER` 指向 Blender 可执行文件，其次是 PATH 中的 blender 或 macOS 标准安装位置。
2. `PLOTFORGE_PYTHON` 指向安装 bpy 的 Python 解释器，或当前可导入 bpy 的 Python。
3. 与 plotforge 同级的 `.plotforge_render/bin/python3`。不随源码包发布。

已测试 Python 3.11、bpy 4.5.18 和 NumPy 1.26.4 作为后端，主程序可使用另一版本的 Python。新环境可按需建立独立后端。

```bash
python3.11 -m venv .plotforge_render
.plotforge_render/bin/python3 -m pip install "bpy==4.5.18" "numpy==1.26.4"
```

## 坐标和物体

Z 轴竖直向上，XY 平面是地面。统一场景单位，所有旋转角均为度。用 Scene().add(a, b, ...) 接受单个物体或嵌套列表。简图优先少面数、少灯、较小的图片和低采样。复杂修改可直接保存工程，在 Blender 里继续。

|调用|主要参数与约定|
|---|---|
|box(size)|长、宽、高沿 XYZ。默认 (2,1,1)。底面放地上时 center 的 z 为高度一半|
|sphere(radius)|默认半径 1，rings=20、sides=40 控制经纬分段，默认平滑|
|cylinder(radius, height)|两个默认值为 1。end_radius=None 与底面同径，为 0 时得到圆锥。sides=48|
|lathe(profile)|依次给出半径与高度，沿外壁从下至上、内壁从上至下，半径 0 闭合端面。sides=64|
|surface(x, y, z)|一维 x、y 和二维 z。每行对应一个 y，列对应 x。仅显示几何表面，不自动添加数据坐标轴|
|mesh(vertices, faces)|局部三维顶点，面片为从 0 起的索引，外侧逆时针。闭合网格适合布尔运算|
|共有参数|center=(0,0,0)，rotation=(0,0,0) 为绕 XYZ 的角度，material 可传颜色或 Material。name 定义工程中的物体名。bevel=0 为倒角宽，segments=3 为倒角段数。smooth 控制法线平滑。top 给水平朝上的面指定独立材质|
|body.cut(tool, operation)|返回新物体，工具用世界坐标。difference 开孔、intersect 取交集、union 合并。刀具应有厚度并穿过目标|
|body.point(u,v,z=1)|长方体上从左后至右前的比例位置，z 为相对底面的高度比例。返回旋转和平移后的世界坐标|
|body.pixel(x,y)|由贴图原始像素定位到长方体顶面。只适用于未切除的平直区域|

## 材质与图片

|参数|默认与用途|
|---|---|
|Material.color|#cedfdd，sRGB 颜色。贴图的透明处显示底色|
|roughness、metallic、specular|0.68、0、0.35，依次控制粗糙度、金属感与镜面反射强度，范围 0 到 1|
|transmission、ior、alpha|0、1.5、1。透射与折射率模拟玻璃。alpha 是整体不透明度。玻璃建议增加反弹次数|
|grain、detail|24、3。单位长度的噪声频率与细节层次，数值过大可能增加计算开销|
|variation、bump、pores|默认均为 0。分别控制明暗变化、凹凸法线与孔隙纹理。pores 需配合 variation 或 bump。真实穿孔用 cut|
|texture|传 Texture(source)。按物体局部 XY 平面投影，适合样块顶面。任意曲面展开请在 Blender 中处理|
|Texture.source|路径、图片对象或 uint8 数组。按 EXIF 校正，原图左上为原点，右和下方向为正|
|crop、units|默认整个原图，(左,上,右,下) 按 px 像素边界或 relative 比例，右下边界不含|
|fit、align|默认 cover 等比铺满。contain 保留全部并留透明边，stretch 拉伸。align=(0.5,0.5) 居中，(0,0) 保留左上|
|flip_x、flip_y、limit|默认不翻转。limit=2048 限制贴图长边，放大窗仍读取原图。uv(pixel, aspect) 将原图像素转为面比例，aspect 为宽深比|

## 灯光、相机和导出

|参数|含义|
|---|---|
|Scene.camera、lights|默认 Camera() 与 studio()。studio(key=600, fill=220, rim=380, softness=4) 生成主、辅、轮廓三灯。lights=() 只保留环境光|
|ambient、ambient_color|环境光强度 0.43，颜色 #f6fbff。环境光越强，暗部越亮|
|floor、ground|地面高度默认 0，None 关闭地面与落影。透明时仅接收阴影，非透明时使用 ground 的 Material|
|Light.position、target、color|灯的位置、指向点、光色。默认 (-4,-4,7)、原点、#fff6e8|
|kind、power、size|area 面光默认 620 W，直径 5。point 点光和 spot 聚光采用半径。sun 太阳光功率为辐照度，宜从 1 到 3 起试|
|angle、blend、shadows|默认 48 度、0.45、True。angle 表示聚光锥角或太阳视直径，blend 调节光斑边缘，shadows 控制单灯阴影|
|Camera.position、target|默认 (-6,-10,7) 看向 (0,0,0.6)。roll 旋转画面，shift 以画幅比例偏移取景|
|projection、scale、lens|ortho 正交，scale=8 越大拍得越宽。perspective 透视，lens=52 mm 越大视野越窄|
|clip、fstop|默认近远裁切 (0.01,1000)，fstop=None 关闭景深。填写光圈值后对焦 target|
|render(size, samples, threads)|默认 720 × 480、4 次采样和 4 个渲染线程。按需增加，线程上限仅针对渲染。关掉地面或降低分辨率有助于快速预览|
|bounces、denoise、threshold|默认 4 次反弹、开启降噪、0.08 自适应阈值。阈值越小越倾向多采样，samples 限制上限|
|transparent、exposure、seed|默认透明、0 档曝光、随机种子 26。曝光加 1 约等于线性亮度翻倍|
|timeout、blend|子进程默认限时 240 秒。blend 指定新工程路径，图片打包进工程。已有工程拒绝覆盖。文字与引线在渲染之后合成，保留在导出图中|

## 三维位置和二维标注

render 返回继承 Drawing 的 Render。原始图像在 frame，画布宽恒为 1000，高按比例确定，左下角为原点。字体沿用 Times New Roman 与宋体。投影不判断锚点是否被其他物体遮挡。

- project(xyz) 把世界坐标投影为画布位置。可直接配合 line、arrow、text、oval、image、add。
- label(xyz, text, at) 的 at 是文字位置，elbow 是一组画布折点。size=15、color、lw=1、dot=7、ha 控制字号、颜色、线宽、锚点直径和水平对齐。
- dimension(a,b,label=None) 以三维距离生成尺寸，unit 仅加单位后缀，offset=(0,10) 以 pt 偏移。传 label 可自定义文字。
- zoom(body,pixel,at) 从原图像素位置取样。source_radius=100 是像素半径，取样框须位于原图内。radius=90 为画布半径，border=5 控制留白，color、lw 调节引线。这里展示原照片局部，不包含三维光照。
- save(path) 默认保留渲染尺寸和透明设置，同名自动编号。SVG 与 PDF 中三维主体和放大区域是位图，轮廓标注为矢量。增大导出 dpi 不能恢复原图没有的细节。

实际材料参数以实测数据为准。颗粒为可相交的简化多面体，粗糙度和颜色用于说明，不作为测量结果。

## 组件尺寸

|方法|常用设置|
|---|---|
|block(layers)|自下而上给出 (名称,厚度,材质)，width=5、depth=3.5、origin 为底面中心，gap=0 为层间距，bevel=0.012 为倒角，top 仅覆盖最高层顶面|
|particles(center)|count=240，radius=1 为分布半径，height=0.35 为堆高，size=(0.035,0.09) 为半径区间，colors 为调色板，irregularity=0.32，seed=26。每种颜色只建立一个网格|
|dish(center)|底面中心，radius=1、height=0.24、wall=0.055 控制皿半径、高度、壁厚|
|mortar(center)|radius=1，pestle=True 附研杵，angle=32 调节研杵倾斜|
|sieve(center)|radius=1、height=0.28 为筛框尺寸，pitch=0.13 为筛丝间距，wire=0.009 为丝半径。示意图避免使用过密的筛网|
|bottle(center)|radius=0.55、height=1.65，cap 控制瓶盖颜色或用 None 去掉。以上器皿均可传 material|
|brush(tip)|笔尖位置，length=2，angle=53 为相对竖直的倾角，azimuth=0 为水平旋转。handle、paint 设置笔杆和笔尖颜色|
