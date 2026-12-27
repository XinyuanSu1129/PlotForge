# 图片、分组与轻量材质

## 照片工作流

Photo(source) 接收路径、Pillow 图像或 uint8 数组。按 EXIF 校正方向，在副本上按顺序操作。每步返回自身，.image 为当前 RGBA 图像，.history 为处理记录。save_history(path) 保存 JSON，已有文件不覆盖。记录用于核查参数，不包含图像或校准依据。 示例 image_comparison 的处理记录保存在 examples/data，与 examples/images 中生成图片按同名（含自动编号）对应。

|方法|参数与约定|
|---|---|
|crop(box, units="px", dpi=None)|左、上、右、下，右下边界不含。relative 为比例，mm 必须指定该步源图的 dpi|
|resize(width,height=None)|像素。单宽等比缩放，双尺寸等比放入框内|
|perspective(corners,size)|左上顺时针四角像素校正为正视矩形，size 是输出宽高。反向贴图使用 Drawing.surface_image|
|mask(shape)|circle、ellipse 或归一化多边形，保留原透明度|
|rotate(angle,expand=True)|逆时针角度，默认扩展以容纳四角|
|adjust(brightness=1, contrast=1, saturation=1)|仅显式调用才调整，1 保持原值。科研图片请保留原始版本及变更记录|
|tile(cols,rows)|重复平铺，最多 4096 块、3600 万像素|

[比例尺与裁剪](../examples/recipes/image_scale_bar.py) 使用模拟孔隙截面，假设每像素 0.01 mm，原图 200 像素对应 2 mm。换图时需要重新标定。[局部放大](../examples/recipes/image_magnifier.py) 通过引线对应原图选区和放大窗。

Drawing.image 和 surface_image 返回 ImageLayer。point(x,y) 把输入图像像素映射到画布，pixel(x,y) 反查，uv(u,v) 按目标面比例定位，左上为零。若用 Photo.image 输入，像素指处理后的图片。遮罩和裁剪外的点为外推。先完成分组变换，再在画布根坐标添加 magnifier(source,layer,point,center,radius=55,span=90) 或 scale_bar(layer,start,pixels,label)。放大镜点和 span 用原图像素，圆心和半径用画布单位。比例尺从原图起点向右量取，需自行标定；透视表面上的标尺仅适用于该局部方向。

## 组件与纹理

- 用 group 建立嵌套局部坐标，或用 symbol(name, draw, origin=...) 记录可重复使用的绘制函数。copy_group(name,new_name,...) 重新执行该函数，不深复制画布，随机纹理可能不同。
- transform_group 支持 dx、dy、angle、scale、flip_x、flip_y、skew=(横向角,纵向角)、zorder。以自身原点为中心，平移按父坐标，标量 scale 锁定宽高比。arrange(names,start,step) 对齐原点并等距排布。已有文字字号与线宽保持物理尺寸。
- Layer.texture 新增 linear、radial、rough、crack、wave、grid、cross、honeycomb。渐变和粗糙度用小位图，线纹批量绘制。spacing 控制基本间距，density 增大会缩小间距。
- Drawing(draft=True) 在创建时限制每次颗粒数量、关闭颗粒切面、简化阴影并限制贴图采样。正式导出需用 draft=False 重建。preview 仅改变导出分辨率，不重建场景。两种模式的随机颗粒细节可能不同。

[图像处理](../examples/recipes/image_comparison.py) · [分组复制](../examples/recipes/process_diagram.py) · [纹理对照](../examples/recipes/material_section.py) · [草稿对照](../examples/recipes/draft_preview.py)
