# 参数手册

优先使用 [2.3.1 统一参数名称](docs/PARAMETER_NAMES.md)，本表保留原始签名与历史名称。


[分组覆盖和参数查询](docs/API.md) · [图后编辑](docs/EDITING.md) · [图像、分组与纹理](docs/IMAGING.md) · [物理排版](docs/LAYOUT.md) · [组合示例](docs/RECIPES.md)

[数据入口和 result](docs/DATA.md) · [Style.annotations](docs/ANNOTATIONS.md) · [图层与主题](docs/STYLES.md) · [自由画布](docs/DRAWING.md) · [图片剪裁与贴图](docs/DRAWING.md#图片裁剪与表面贴图)

通用样式用 Style 组合，图型专用选项直接传给方法。完整调用请点击各方法名。默认值以签名为准，None 常表示自动选择。

[三维场景、材质、相机、灯光与标注](docs/RENDERING.md)

## Canvas

|参数|默认值|说明|
|---|---|---|
|size|<code>None</code>|宽、高；空值沿用各图比例|
|face|<code>white</code>|图外底色|
|gradient|<code>sage</code>|auto、预设名、色标序列或 None|
|angle|<code>90</code>|0 向右，90 向上|
|opacity|<code>1.0</code>|渐变不透明度|
|palette|<code>19 色</code>|离散系列颜色，按顺序取用|

## Axis

|参数|默认值|说明|
|---|---|---|
|label|<code>None</code>|坐标轴标题，空值沿用图型设置|
|limits|<code>None</code>|上下限可分别留空|
|scale|<code>None</code>|linear、log、symlog、logit|
|ticks|<code>None</code>|手动刻度位置|
|labels|<code>None</code>|与 ticks 等长|
|step|<code>None</code>|线性等距主刻度|
|minor|<code>None</code>|每个主刻度区间细分份数|
|decimals|<code>None</code>|小数位|
|formatter|<code>None</code>|如 "{x:.1%}"|
|rotation|<code>None</code>|刻度文字角度|
|reverse|<code>None</code>|True 反向，False 正向|
|labelpad|<code>6</code>|标题与刻度距离|

## Frame

|参数|默认值|说明|
|---|---|---|
|direction|<code>in</code>|主次刻度方向|
|top|<code>True</code>|顶边刻度|
|right|<code>True</code>|右边刻度|
|length|<code>4.2</code>|主刻度长度|
|width|<code>0.85</code>|主刻度宽度|
|minor_length|<code>2.4</code>|次刻度长度|
|minor_width|<code>0.65</code>|次刻度线宽|
|pad|<code>5</code>|刻度数字间隔|
|border|<code>0.95</code>|四边轴框线宽|
|color|<code>#28282a</code>|颜色|
|grid|<code>None</code>|None 自动跳过色块、饼图等|
|grid_axis|<code>both</code>|x、y、both|
|grid_which|<code>major</code>|major 主刻度、minor 次刻度或 both|
|grid_color|<code>#71767c</code>|网格色|
|grid_alpha|<code>0.28</code>|网格透明度，0 隐藏、1 不透明|
|grid_width|<code>0.6</code>|网格线宽|
|grid_style|<code>-</code>|网格线型|

## Type

|参数|默认值|说明|
|---|---|---|
|title|<code>18</code>|标题字号|
|label|<code>16</code>|轴标题字号|
|tick|<code>13</code>|刻度字号|
|legend|<code>12</code>|图例字号|
|note|<code>11</code>|注释字号|
|weight|<code>bold</code>|字重|
|color|<code>#171719</code>|颜色|
|title_pad|<code>9</code>|图题与坐标轴间距|

## Legend

|参数|默认值|说明|
|---|---|---|
|visible|<code>None</code>|None 保留图型选择|
|location|<code>None</code>|图例定位，如 upper right|
|anchor|<code>None</code>|坐标轴相对位置|
|columns|<code>None</code>|图例列数|
|frame|<code>True</code>|是否绘制图例边框|
|face|<code>white</code>|图例底色|
|edge|<code>#565656</code>|图例框线颜色|
|opacity|<code>0.82</code>|图例底色不透明度|
|title|<code>None</code>|图例标题文本|
|spacing|<code>0.4</code>|图例条目行距，重建图例时生效|
|handle|<code>1.8</code>|图例示意线长度，重建图例时生效|

## Marks

|参数|默认值|说明|
|---|---|---|
|vertical|<code>()</code>|竖直参考线位置|
|horizontal|<code>()</code>|水平参考线位置|
|xbands|<code>()</code>|((左端, 右端), ...)|
|ybands|<code>()</code>|ybands|
|notes|<code>()</code>|((x, y, 文字), ...)|
|offset|<code>(5, 7)</code>|文字偏移，单位 pt|
|arrow|<code>None</code>|箭头样式，如 ->|
|color|<code>#964038</code>|颜色|
|line|<code>--</code>|参考线型|
|width|<code>1.1</code>|参考线宽度|
|shade|<code>#edc059</code>|区间填色|
|alpha|<code>0.23</code>|区间不透明度|

## Export

|参数|默认值|说明|
|---|---|---|
|formats|<code>('png',)</code>|可同时导出 png、pdf、svg、tiff 等|
|dpi|<code>None</code>|统一指定时优先于方法 dpi|
|tight|<code>True</code>|按内容裁边，False 保留精确画布比例|
|padding|<code>0.12</code>|紧裁边留白，单位英寸|
|transparent|<code>False</code>|图外背景透明；隐藏渐变请同时设 gradient=None|
|name|<code>None</code>|自定义文件名主体，不含扩展名|
|prefix|<code></code>|文件名前缀|
|suffix|<code></code>|文件名后缀|

## 序列与版式

### [plot_errorbar](examples/plot_errorbar.py) · 年度测量与误差

QQQ 区间 · TQQ 区间 ｜ [图](examples/images/plot_errorbar.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|yerr|<code>None</code>|纵向误差幅度，非对称时依次给下误差和上误差|
|xerr|<code>None</code>|横向误差幅度，与 yerr 结构一致|
|marker|<code>'o'</code>|数据点的标记形状|
|size|<code>6</code>|散点面积或尺寸变量，折线标记用 pt|
|capsize|<code>4</code>|误差棒端帽长度，单位 pt|
|capthick|<code>1.2</code>|端帽粗细，单位 pt|
|linewidth|<code>1.8</code>|图形主体的线宽，单位 pt|
|elinewidth|<code>1.1</code>|误差棒线宽，单位 pt|
|ecolor|<code>None</code>|误差棒颜色|
|linestyle|<code>'-'</code>|连线样式，虚线可用双连字符|
|every|<code>1</code>|每隔多少个样本绘制一次误差|
|hollow|<code>True</code>|是否使用白色填充的空心点|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_band](examples/plot_band.py) · 测量上下界

QQQQ 区间 · TQQQ 区间 ｜ [图](examples/images/plot_band.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|lower|<code>_empty</code>|区间下端点，使用原始量纲|
|upper|<code>_empty</code>|区间上端点，使用原始量纲|
|alpha|<code>0.22</code>|不透明度，0 全透明，1 不透明|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|where|<code>None</code>|阶梯跳转方向或区间带的布尔掩码|
|interpolate|<code>True</code>|是否求出边界交点后再填充|
|step|<code>None</code>|填充采用的阶梯方向，None 表示连续|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_mean_ci](examples/plot_mean_ci.py) · 重复观测均值与 95% 置信区间

QQ 重复 ｜ [图](examples/images/plot_mean_ci.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|samples|<code>_empty</code>|二维重复观测，列与横坐标对齐|
|confidence|<code>0.95</code>|置信水平，均值区间用比例，回归图用百分数|
|alpha|<code>0.22</code>|不透明度，0 全透明，1 不透明|
|marker|<code>'o'</code>|数据点的标记形状|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_step](examples/plot_step.py) · 阶梯响应

QQ 有序 · TQ 有序 ｜ [图](examples/images/plot_step.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|where|<code>'post'</code>|阶梯跳转方向或区间带的布尔掩码|
|baseline|<code>None</code>|基线位置或堆叠算法，精确率图中控制基准线|
|alpha|<code>0.2</code>|不透明度，0 全透明，1 不透明|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_stem](examples/plot_stem.py) · 离散采样

QQ 有序 ｜ [图](examples/images/plot_stem.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|bottom|<code>0</code>|脉冲图的起始基线|
|orientation|<code>'vertical'</code>|vertical 为纵向，horizontal 为横向|
|size|<code>6</code>|散点面积或尺寸变量，折线标记用 pt|
|linewidth|<code>1.5</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_stackarea](examples/plot_stackarea.py) · 分组面积

CTQ 汇总 · QQQ+ 有序 · TQQ+ 有序 ｜ [图](examples/images/plot_stackarea.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|labels|<code>None</code>|与数据按位置对应的类别名称|
|baseline|<code>'zero'</code>|基线位置或堆叠算法，精确率图中控制基准线|
|normalize|<code>False</code>|是否转为占比；混淆矩阵可选 true、pred、all|
|alpha|<code>0.83</code>|不透明度，0 全透明，1 不透明|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_rolling](examples/plot_rolling.py) · 滚动统计

QQ 有序 · TQ 有序 ｜ [图](examples/images/plot_rolling.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|window|<code>7</code>|滚动窗口中的观测数|
|center|<code>True</code>|滚动窗口居中或圆环中心文本|
|min_periods|<code>None</code>|计算窗口所需最少观测数|
|spread|<code>1</code>|带宽相对于滚动标准差的倍数|
|raw_alpha|<code>0.38</code>|原始曲线不透明度|
|band_alpha|<code>0.18</code>|区间带不透明度|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_dual_axis](examples/plot_dual_axis.py) · 数量与比率

QQQ 有序 · TQQ 有序 ｜ [图](examples/images/plot_dual_axis.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|left|<code>_empty</code>|左轴数据|
|left_kind|bar|bar 柱形，line 双折线|
|line_width|2|曲线宽度 pt|
|marker_size|6|标记直径 pt|
|right|<code>_empty</code>|右轴折线系列|
|left_label|<code>'Left'</code>|左纵轴的量名与单位|
|right_label|<code>'Right'</code>|右纵轴的量名与单位|
|right_color|<code>'#ae4438'</code>|右侧曲线与刻度颜色|
|bar_width|<code>0.6</code>|柱宽，使用横轴数据单位|
|right_limits|<code>None</code>|右纵轴上下限|
|alpha|<code>0.78</code>|不透明度，0 全透明，1 不透明|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_panels](examples/plot_panels.py) · 四组测量

CTQ 汇总 · QQQ+ 有序 · TQQ+ 有序 ｜ [图](examples/images/plot_panels.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|titles|<code>None</code>|各面板标题，按先行后列排列|
|columns|<code>2</code>|子图列数或矩阵列标签，曲面图中为列采样上限|
|sharex|<code>True</code>|是否共享横轴刻度和范围|
|sharey|<code>False</code>|是否共享纵轴刻度和范围|
|errors|<code>None</code>|与数据同形的误差数组|
|marker|<code>'o'</code>|数据点的标记形状|
|capsize|<code>3</code>|误差棒端帽长度，单位 pt|
|width_height|<code>(10, 7)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_inset](examples/plot_inset.py) · 局部放大

QQ 有序 ｜ [图](examples/images/plot_inset.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|xlim|<code>_empty</code>|放大区域的横坐标范围|
|ylim|<code>_empty</code>|放大区域的纵坐标范围|
|bounds|<code>(0.09, 0.55, 0.36, 0.36)</code>|插图左、下、宽、高，使用主图比例|
|edge|<code>'#6f4541'</code>|放大框边缘色|
|linewidth|<code>1.8</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

## 分类比较与构成

### [plot_grouped_bar](examples/plot_grouped_bar.py) · 分组柱形

CCQ 汇总 · CTQ 汇总 · CQQ+ 汇总 ｜ [图](examples/images/plot_grouped_bar.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|series|<code>None</code>|系列名或按名称组织的系列字典|
|errors|<code>None</code>|与数据同形的误差数组|
|width|<code>0.8</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|capsize|<code>3</code>|误差棒端帽长度，单位 pt|
|horizontal|<code>False</code>|是否切换成横向排列|
|show_values|<code>False</code>|是否显示数值标注|
|fmt|<code>'%.1f'</code>|数值显示模板，柱标签使用百分号格式|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_stacked_bar](examples/plot_stacked_bar.py) · 堆叠柱形

CCQ 汇总 · CTQ 汇总 · CQQ+ 汇总 ｜ [图](examples/images/plot_stacked_bar.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|series|<code>None</code>|系列名或按名称组织的系列字典|
|width|<code>0.68</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|normalize|<code>False</code>|是否转为占比；混淆矩阵可选 true、pred、all|
|horizontal|<code>False</code>|是否切换成横向排列|
|edgecolor|<code>'white'</code>|图元边界颜色|
|linewidth|<code>0.8</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_lollipop](examples/plot_lollipop.py) · 分类排序

CQ 汇总 ｜ [图](examples/images/plot_lollipop.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|baseline|<code>0</code>|基线位置或堆叠算法，精确率图中控制基准线|
|size|<code>80</code>|散点面积或尺寸变量，折线标记用 pt|
|linewidth|<code>1.7</code>|图形主体的线宽，单位 pt|
|sort|<code>True</code>|是否按数值从小到大排列|
|show_values|<code>True</code>|是否显示数值标注|
|fmt|<code>'{:.1f}'</code>|数值显示模板，柱标签使用百分号格式|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_dumbbell](examples/plot_dumbbell.py) · 配对比较

CQQ 配对 ｜ [图](examples/images/plot_dumbbell.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|before|<code>_empty</code>|配对观测的初始值|
|after|<code>_empty</code>|配对观测的结束值|
|series|<code>('Before', 'After')</code>|系列名或按名称组织的系列字典|
|size|<code>70</code>|散点面积或尺寸变量，折线标记用 pt|
|link|<code>'#858585'</code>|配对连接线色|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_waterfall](examples/plot_waterfall.py) · 阶段增减

CQ 有序 ｜ [图](examples/images/plot_waterfall.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|changes|<code>_empty</code>|各阶段增减量，下降用负数|
|total_label|<code>'Total'</code>|最后一列总计名称，None 省略|
|negative|<code>'#b04940'</code>|负增量填充色|
|total_color|<code>'#55775a'</code>|合计柱颜色|
|width|<code>0.7</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|show_values|<code>True</code>|是否显示数值标注|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_donut](examples/plot_donut.py) · 样本构成

CQ 汇总 ｜ [图](examples/images/plot_donut.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|width|<code>0.4</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|startangle|<code>90</code>|第一个扇区起始角度，单位度|
|center|<code>''</code>|滚动窗口居中或圆环中心文本|
|autopct|<code>'%1.0f%%'</code>|扇区占比格式|
|pctdistance|<code>0.8</code>|比例文字到圆心的半径倍数|
|labeldistance|<code>1.08</code>|类别文字到圆心的半径倍数|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_funnel](examples/plot_funnel.py) · 逐级筛选

CQ 汇总 ｜ [图](examples/images/plot_funnel.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|height|<code>0.86</code>|条形高度，使用类别间距单位|
|percent|<code>True</code>|显示首阶段占比或数量|
|fmt|<code>'{:.0f}'</code>|数值显示模板，柱标签使用百分号格式|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_bubble](examples/plot_bubble.py) · 多变量气泡

QQQ 样本 · QQQQ 样本 ｜ [图](examples/images/plot_bubble.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|size|<code>_empty</code>|散点面积或尺寸变量，折线标记用 pt|
|hue|<code>None</code>|颜色编码的连续变量，与观测一一对应|
|cmap|<code>'coolwarm'</code>|连续数值的颜色映射名称|
|max_area|<code>400</code>|最大气泡面积，单位 pt²|
|alpha|<code>0.78</code>|不透明度，0 全透明，1 不透明|
|edgecolor|<code>'white'</code>|图元边界颜色|
|bar_label|<code>''</code>|色条的量名与单位|
|labels|<code>None</code>|与数据按位置对应的类别名称|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_bubble_matrix](examples/plot_bubble_matrix.py) · 五个时段的研究方向

CCQ 汇总 · CTQ 汇总 ｜ [图](examples/images/plot_bubble_matrix.png)

|参数|默认值|用途|
|---|---|---|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|rows|<code>None</code>|行标签或曲面行采样上限|
|columns|<code>None</code>|子图列数或矩阵列标签，曲面图中为列采样上限|
|max_area|<code>390</code>|最大气泡面积，单位 pt²|
|cmap|<code>'coolwarm'</code>|连续数值的颜色映射名称|
|annotate|<code>True</code>|是否显示每个单元的数值|
|fmt|<code>'{:g}'</code>|数值显示模板，柱标签使用百分号格式|
|bar_label|<code>''</code>|色条的量名与单位|
|vmin|<code>None</code>|色标低端数值|
|vmax|<code>None</code>|色标高端数值|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_timeline](examples/plot_timeline.py) · 阶段进度

CQQ 区间 ｜ [图](examples/images/plot_timeline.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|按起始顺序列出的阶段名|
|start|<code>_empty</code>|每个阶段的起点|
|end|<code>_empty</code>|每个阶段的终点|
|height|<code>0.58</code>|条形高度，使用类别间距单位|
|progress|<code>None</code>|各阶段完成比例，介于 0 与 1 之间|
|remaining|<code>'#c5d1dc'</code>|未完成部分的底色|
|today|<code>None</code>|参考线位置，与起止点同单位|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_count](examples/plot_count.py) · 分类频数

C 样本 ｜ [图](examples/images/plot_count.png)

|参数|默认值|用途|
|---|---|---|
|categories|<code>_empty</code>|每条记录的类别，不需要提前计数|
|order|<code>None</code>|拟合多项式阶数|
|normalize|<code>False</code>|是否转为占比；混淆矩阵可选 true、pred、all|
|horizontal|<code>False</code>|是否切换成横向排列|
|dropna|<code>True</code>|是否忽略缺失值|
|width|<code>0.68</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|show_values|<code>True</code>|是否显示数值标注|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_contingency](examples/plot_contingency.py) · 分类列联

CC 配对 ｜ [图](examples/images/plot_contingency.png)

|参数|默认值|用途|
|---|---|---|
|first|<code>_empty</code>|逐行对齐的分类向量|
|second|<code>_empty</code>|逐行对齐的分类向量|
|normalize|<code>False</code>|index 按行，columns 按列，all 全表，False 为频数|
|cmap|<code>'YlGnBu'</code>|连续数值的颜色映射名称|
|annotate|<code>True</code>|是否显示每个单元的数值|
|margins|<code>False</code>|是否附加行列合计|
|width_height|<code>(8, 5)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

## 空间场与多维坐标

### [plot_contour](examples/plot_contour.py) · 标量场等值线

QQQ 网格 ｜ [图](examples/images/plot_contour.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|z|<code>_empty</code>|高度值，网格行对应 y、列对应 x|
|levels|<code>14</code>|等值线层数或阈值序列|
|cmap|<code>'viridis'</code>|连续数值的颜色映射名称|
|filled|<code>True</code>|是否填充等值区域|
|labels|<code>False</code>|是否显示等值线数值|
|linewidth|<code>0.6</code>|图形主体的线宽，单位 pt|
|bar_label|<code>''</code>|色条的量名与单位|
|alpha|<code>0.9</code>|不透明度，0 全透明，1 不透明|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_surface](examples/plot_surface.py) · 三维曲面

QQQ 网格 ｜ [图](examples/images/plot_surface.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|z|<code>_empty</code>|高度值，网格行对应 y、列对应 x|
|cmap|<code>'viridis'</code>|连续数值的颜色映射名称|
|elevation|<code>28</code>|观察仰角，单位度|
|azimuth|<code>-55</code>|水平方位角，单位度|
|alpha|<code>0.93</code>|不透明度，0 全透明，1 不透明|
|rows|<code>60</code>|行标签或曲面行采样上限|
|columns|<code>60</code>|子图列数或矩阵列标签，曲面图中为列采样上限|
|linewidth|<code>0.15</code>|图形主体的线宽，单位 pt|
|bar_label|<code>''</code>|色条的量名与单位|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_wireframe](examples/plot_wireframe.py) · 三维网格

QQQ 网格 ｜ [图](examples/images/plot_wireframe.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|z|<code>_empty</code>|高度值，网格行对应 y、列对应 x|
|stride|<code>3</code>|相邻绘制位置跨越的网格数|
|linewidth|<code>0.8</code>|图形主体的线宽，单位 pt|
|elevation|<code>28</code>|观察仰角，单位度|
|azimuth|<code>-55</code>|水平方位角，单位度|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_quiver](examples/plot_quiver.py) · 矢量场

QQQQ 网格 ｜ [图](examples/images/plot_quiver.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|u|<code>_empty</code>|水平向量分量，形状与网格一致|
|v|<code>_empty</code>|垂直向量分量，形状与网格一致|
|stride|<code>1</code>|相邻绘制位置跨越的网格数|
|scale|<code>None</code>|箭头缩放分母，越大越短|
|pivot|<code>'middle'</code>|箭头对齐位置|
|width|<code>0.005</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|cmap|<code>'viridis'</code>|连续数值的颜色映射名称|
|bar_label|<code>'Speed'</code>|色条的量名与单位|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_stream](examples/plot_stream.py) · 流线场

QQQQ 网格 ｜ [图](examples/images/plot_stream.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|u|<code>_empty</code>|水平向量分量，形状与网格一致|
|v|<code>_empty</code>|垂直向量分量，形状与网格一致|
|density|<code>1.1</code>|概率密度开关，流线图中为布线密度|
|cmap|<code>'viridis'</code>|连续数值的颜色映射名称|
|linewidth|<code>1.2</code>|图形主体的线宽，单位 pt|
|arrowsize|<code>1.2</code>|流向箭头相对大小|
|direction|<code>'both'</code>|积分方向，默认向前和向后|
|bar_label|<code>'Speed'</code>|色条的量名与单位|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_radar](examples/plot_radar.py) · 多指标比较

CQQQ+ 矩阵 ｜ [图](examples/images/plot_radar.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|series|<code>_empty</code>|系列名或按名称组织的系列字典|
|maximum|<code>1</code>|雷达图半径上限|
|alpha|<code>0.16</code>|不透明度，0 全透明，1 不透明|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|marker|<code>'o'</code>|数据点的标记形状|
|clockwise|<code>True</code>|是否按顺时针排列|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_rose](examples/plot_rose.py) · 方位分布

Q 样本 ｜ [图](examples/images/plot_rose.png)

|参数|默认值|用途|
|---|---|---|
|angles|<code>_empty</code>|方向样本，可含负角度|
|bins|<code>16</code>|分箱数、边界或分箱算法|
|degrees|<code>True</code>|True 使用度，False 使用弧度|
|weights|<code>None</code>|每个观测的相对权重|
|area|<code>True</code>|是否按面积而非半径表示频数|
|offset|<code>'N'</code>|极坐标零度的方向|
|gap|<code>0.08</code>|扇区间隔比例|
|alpha|<code>0.84</code>|不透明度，0 全透明，1 不透明|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_scatter3d](examples/plot_scatter3d.py) · 三维散点

QQQ 样本 · QQQQ 样本 ｜ [图](examples/images/plot_scatter3d.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|z|<code>_empty</code>|高度值，网格行对应 y、列对应 x|
|hue|<code>None</code>|颜色编码的连续变量，与观测一一对应|
|size|<code>34</code>|散点面积或尺寸变量，折线标记用 pt|
|marker|<code>'o'</code>|数据点的标记形状|
|cmap|<code>'plasma'</code>|连续数值的颜色映射名称|
|alpha|<code>0.8</code>|不透明度，0 全透明，1 不透明|
|elevation|<code>24</code>|观察仰角，单位度|
|azimuth|<code>-50</code>|水平方位角，单位度|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_trajectory3d](examples/plot_trajectory3d.py) · 螺旋轨迹

QQQ 有序 ｜ [图](examples/images/plot_trajectory3d.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|z|<code>_empty</code>|高度值，网格行对应 y、列对应 x|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|mark_ends|<code>True</code>|是否区分起点与终点|
|elevation|<code>23</code>|观察仰角，单位度|
|azimuth|<code>-55</code>|水平方位角，单位度|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_ternary](examples/plot_ternary.py) · 三元组成

QQQ 组成 ｜ [图](examples/images/plot_ternary.png)

|参数|默认值|用途|
|---|---|---|
|parts|<code>_empty</code>|每行三个非负组成量|
|labels|<code>('A', 'B', 'C')</code>|与数据按位置对应的类别名称|
|divisions|<code>5</code>|每条三角边的等分数|
|groups|None|每行一个分组标签|
|cartoon|False|彩底、描边与阴影|
|show_ticks|False|百分比刻度|
|marker|o|点标记|
|line_width|1.3|三角形外框线宽 pt|
|size|<code>36</code>|散点面积或尺寸变量，折线标记用 pt|
|alpha|<code>0.8</code>|不透明度，0 全透明，1 不透明|
|grid_color|<code>'#a6a69b'</code>|三角坐标辅助网线颜色|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

## 分布、区间与统计诊断

### [plot_histogram](examples/plot_histogram.py) · 频数直方

Q 样本 ｜ [图](examples/images/plot_histogram.png)

|参数|默认值|用途|
|---|---|---|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|bins|<code>'auto'</code>|分箱数、边界或分箱算法|
|density|<code>False</code>|概率密度开关，流线图中为布线密度|
|cumulative|<code>False</code>|是否累计计数|
|range_|<code>None</code>|直方图的统计区间|
|weights|<code>None</code>|每个观测的相对权重|
|alpha|<code>0.82</code>|不透明度，0 全透明，1 不透明|
|edgecolor|<code>'white'</code>|图元边界颜色|
|orientation|<code>'vertical'</code>|vertical 为纵向，horizontal 为横向|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_ecdf](examples/plot_ecdf.py) · 经验累积分布

Q 样本 ｜ [图](examples/images/plot_ecdf.png)

|参数|默认值|用途|
|---|---|---|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|complement|<code>False</code>|是否绘制互补概率|
|weights|<code>None</code>|每个观测的相对权重|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|marker|<code>None</code>|数据点的标记形状|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_kde](examples/plot_kde.py) · 核密度估计

Q 样本 ｜ [图](examples/images/plot_kde.png)

|参数|默认值|用途|
|---|---|---|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|bandwidth|<code>None</code>|核密度带宽因子或规则|
|weights|<code>None</code>|每个观测的相对权重|
|points|<code>400</code>|求值网格点数，二维密度图中控制样本叠加|
|cut|<code>3</code>|密度曲线两端延展的核标准差倍数|
|fill|<code>True</code>|是否填充曲线下方或等密度区域|
|alpha|<code>0.25</code>|不透明度，0 全透明，1 不透明|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_hexbin](examples/plot_hexbin.py) · 六边形分箱

QQ 样本 ｜ [图](examples/images/plot_hexbin.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|gridsize|<code>30</code>|横向六边形分箱数量|
|mincnt|<code>1</code>|每个单元显示所需的最少样本数|
|bins|<code>None</code>|分箱数、边界或分箱算法|
|cmap|<code>'YlGnBu'</code>|连续数值的颜色映射名称|
|bar_label|<code>'Count'</code>|色条的量名与单位|
|values|<code>None</code>|观测值或数值矩阵，分组图中每行一个系列|
|reduce|<code>mean</code>|第三变量在格内的汇总函数|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_density2d](examples/plot_density2d.py) · 二维核密度

QQ 样本 ｜ [图](examples/images/plot_density2d.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|levels|<code>9</code>|等值线层数或阈值序列|
|fill|<code>True</code>|是否填充曲线下方或等密度区域|
|cmap|<code>'Blues'</code>|连续数值的颜色映射名称|
|threshold|<code>0.05</code>|密度截断值，帕累托图中为累计百分数|
|bw_adjust|<code>1</code>|带宽乘数，越大越平滑|
|points|<code>False</code>|求值网格点数，二维密度图中控制样本叠加|
|alpha|<code>0.8</code>|不透明度，0 全透明，1 不透明|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_regression](examples/plot_regression.py) · 线性回归与置信带

QQ 样本 ｜ [图](examples/images/plot_regression.png)

|参数|默认值|用途|
|---|---|---|
|x|<code>_empty</code>|横坐标或网格列坐标，按采样顺序传入|
|y|<code>_empty</code>|纵坐标或网格行坐标，与横坐标对应|
|order|<code>1</code>|拟合多项式阶数|
|confidence|<code>95</code>|置信水平，均值区间用比例，回归图用百分数|
|bootstrap|<code>1000</code>|自助重采样次数|
|seed|<code>42</code>|随机种子，固定后可复现|
|size|<code>30</code>|散点面积或尺寸变量，折线标记用 pt|
|alpha|<code>0.65</code>|不透明度，0 全透明，1 不透明|
|line_color|<code>'#ae493b'</code>|曲线颜色|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_correlation](examples/plot_correlation.py) · 相关矩阵

QQ+ 矩阵 ｜ [图](examples/images/plot_correlation.png)

|参数|默认值|用途|
|---|---|---|
|data|<code>_empty</code>|每列一个变量的数值表|
|method|<code>'pearson'</code>|相关系数或聚类的计算方法|
|triangle|<code>'lower'</code>|显示上三角、下三角或完整矩阵|
|annotate|<code>True</code>|是否显示每个单元的数值|
|fmt|<code>'.2f'</code>|数值显示模板，柱标签使用百分号格式|
|cmap|<code>'RdBu_r'</code>|连续数值的颜色映射名称|
|square|<code>True</code>|单元格是否为正方形|
|min_periods|<code>2</code>|计算窗口所需最少观测数|
|width_height|<code>(7, 6)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_strip](examples/plot_strip.py) · 分组散点

CQ 分组 ｜ [图](examples/images/plot_strip.png)

|参数|默认值|用途|
|---|---|---|
|groups|<code>_empty</code>|类别到样本向量的字典|
|jitter|<code>0.18</code>|抖动的横向幅度|
|seed|<code>42</code>|随机种子，固定后可复现|
|size|<code>30</code>|散点面积或尺寸变量，折线标记用 pt|
|alpha|<code>0.72</code>|不透明度，0 全透明，1 不透明|
|mean|<code>True</code>|是否标记平均值，正态图中为均值|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_raincloud](examples/plot_raincloud.py) · 雨云分布

CQ 分组 ｜ [图](examples/images/plot_raincloud.png)

|参数|默认值|用途|
|---|---|---|
|groups|<code>_empty</code>|类别到样本向量的字典|
|width|<code>0.68</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|jitter|<code>0.13</code>|抖动的横向幅度|
|seed|<code>42</code>|随机种子，固定后可复现|
|alpha|<code>0.52</code>|不透明度，0 全透明，1 不透明|
|size|<code>14</code>|散点面积或尺寸变量，折线标记用 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_forest](examples/plot_forest.py) · 估计值与区间

CQQQ 区间 ｜ [图](examples/images/plot_forest.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|estimate|<code>_empty</code>|逐组的点估计|
|lower|<code>_empty</code>|区间下端点，使用原始量纲|
|upper|<code>_empty</code>|区间上端点，使用原始量纲|
|reference|<code>0</code>|参考线的数值位置|
|marker|<code>'s'</code>|数据点的标记形状|
|capsize|<code>4</code>|误差棒端帽长度，单位 pt|
|size|<code>6</code>|散点面积或尺寸变量，折线标记用 pt|
|linewidth|<code>1.5</code>|图形主体的线宽，单位 pt|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_bland_altman](examples/plot_bland_altman.py) · 配对一致性

QQ 配对 ｜ [图](examples/images/plot_bland_altman.png)

|参数|默认值|用途|
|---|---|---|
|first|<code>_empty</code>|第一种测量结果|
|second|<code>_empty</code>|第二种测量结果，须与第一组逐项配对|
|factor|<code>1.96</code>|一致性界限的标准差倍数|
|size|<code>34</code>|散点面积或尺寸变量，折线标记用 pt|
|alpha|<code>0.78</code>|不透明度，0 全透明，1 不透明|
|limit_color|<code>'#a44e40'</code>|一致性界限颜色|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_residuals](examples/plot_residuals.py) · 预测残差

QQ 配对 ｜ [图](examples/images/plot_residuals.png)

|参数|默认值|用途|
|---|---|---|
|observed|<code>_empty</code>|实测值|
|predicted|<code>_empty</code>|预测值|
|standardize|<code>False</code>|是否除以残差样本标准差|
|alpha|<code>0.75</code>|不透明度，0 全透明，1 不透明|
|size|<code>32</code>|散点面积或尺寸变量，折线标记用 pt|
|reference|<code>0</code>|参考线的数值位置|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_precision_recall](examples/plot_precision_recall.py) · 精确率与召回率

CQ 配对 ｜ [图](examples/images/plot_precision_recall.png)

|参数|默认值|用途|
|---|---|---|
|truth|<code>_empty</code>|每个观测的真实标签|
|scores|<code>_empty</code>|每个观测属于正类的得分|
|positive|<code>1</code>|正类对应的标签|
|baseline|<code>True</code>|基线位置或堆叠算法，精确率图中控制基准线|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|alpha|<code>0.12</code>|不透明度，0 全透明，1 不透明|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [plot_pareto](examples/plot_pareto.py) · 帕累托分析

CQ 汇总 ｜ [图](examples/images/plot_pareto.png)

|参数|默认值|用途|
|---|---|---|
|labels|<code>_empty</code>|与数据按位置对应的类别名称|
|values|<code>_empty</code>|观测值或数值矩阵，分组图中每行一个系列|
|threshold|<code>80</code>|密度截断值，帕累托图中为累计百分数|
|width|<code>0.68</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|line_color|<code>'#af4c44'</code>|曲线颜色|
|marker|<code>'o'</code>|数据点的标记形状|
|width_height|<code>(9, 4.8)</code>|画布宽和高，单位英寸|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

## 曲线与散点

### [plot_line](examples/plot_line.py) · 年度变化

QQ 有序 · TQ 有序 ｜ [图](examples/images/plot_line.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|data_df|<code>None</code>|单张数据表|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|image_title|<code>''</code>|图上方标题|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|show_in_one|<code>None</code>|多组数据共用一幅图，背景工具中表示手动给范围|
|width_height|<code>None</code>|画布宽和高，单位英寸|
|show_grid|<code>None</code>|是否显示网格|
|alpha|<code>None</code>|不透明度，0 全透明，1 不透明|
|show_label|<code>None</code>|是否显示系列图例|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|x_min|<code>None</code>|横轴下限|
|x_max|<code>None</code>|横轴上限|
|y_min|<code>None</code>|纵轴下限|
|y_max|<code>None</code>|纵轴上限|
|background_color|<code>None</code>|渐变色图名称|
|background_transparency|<code>None</code>|背景不透明度|
|line_color|<code>None</code>|曲线颜色|
|line_style|<code>None</code>|(str) 最上方线条的风格，即 line 图像线条的风格，默认为线状|
|line_width|<code>None</code>|折线宽度，单位 pt|
|marker|<code>None</code>|数据点的标记形状|
|marker_size|<code>6</code>|标记直径，单位 pt|
|marker_face|<code>'white'</code>|标记填充色，none 为透明|
|marker_edge_width|<code>1.35</code>|标记描边宽度|
|marker_every|<code>1</code>|每隔多少个数据点绘制一次标记|
|value_labels|<code>False</code>|是否逐点显示数值|
|value_format|<code>'{:g}'</code>|大括号格式模板，这里显示整数|
|label_offset|<code>(0, 7)</code>|文字相对数据点的水平和垂直偏移，单位 pt|
|label_every|<code>1</code>|标注间隔，按行计|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `custom_xticks` (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
- `custom_yticks` (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
- `x_rotation` (float) X 轴刻度旋转的角度
- `y_rotation` (float) Y 轴刻度旋转的角度
- `invert_x` (bool) 反转 X 轴，默认为 False
- `invert_y` (bool) 反转 Y 轴，默认为 False
- `target_index` (int / list) 标注点 list，或 int (为索引)
- `annotate_text` (str / list) 标注文字 list，或 str，只有在 target_index 存在的情况下才有意义，
- `fill_area` (bool) 是否填充，默认为 False
- `fill_color` (tuple, str) 填充颜色，默认为线条的颜色，如为 show_in_one 则只能为线条色，只有在 fill_area 为 True 时才有意义
- `fill_alpha` (float) 填充透明度，默认为 0.4，只有在 fill_area 为 True 时才有意义
- `x_marker_range` (tuple) 以 X 轴区域标记，可接受 list 和 tuple，当为 list 时表示闭区间，当为 tuple 时表示开区间
- `x_marker` (str) 以 X 轴区域标记时的标记符号，只有当 x_marker_range 被赋值时才有意义
- `x_marker_color` (str / tuple) 以 X 轴区域标记时的颜色，默认为红色，只有当 x_marker_range 被赋值时才有意义
- `x_marker_size` (int) 以 X 轴区域标记时的标记大小，只有当 x_marker_range 被赋值时才有意义
- `x_marker_interval` (int) 对于以 X 轴区域标记，每几个点标记一个，默认为 1 表示全标记，
- `y_marker_range` (tuple) Y 轴区域标记，可接受 list 和 tuple，当为 list 时表示闭区间，当为 tuple 时表示开区间
- `y_marker` (str) 以y轴区域标记时的标记符号，只有当 y_marker_range 被赋值时才有意义
- `y_marker_color` (str / tuple) 以 Y 轴区域标记时的颜色，默认为蓝色，只有当 y_marker_range 被赋值时才有意义
- `y_marker_size` (int) 以 Y 轴区域标记时的标记大小，只有当 y_marker_range 被赋值时才有意义
- `y_marker_interval` (int) 对于以 Y 轴区域标记，每几个点标记一个，默认为 1 表示全标记，
- `expression` (str) 表达式，用以表达式标记
- `expression_marker` (str) 表达式标记时的符号，只有当 expression 被赋值时才有意义
- `expression_marker_color` (str / tuple) 以表达式记时的颜色，默认为绿色，只有当 expression 被赋值时才有意义
- `expression_marker_size` (int) 以表达式标记时的标记大小，只有当 expression 被赋值时才有意义
- `expression_marker_interval` (int) 对于以表达式标记，每几个点标记一个，默认为 1 表示全标记，
- `max_show`  (bool) 是否显示最大值，默认为 False
- `max_show_marker` (str) 最大值的标记符号，只有 max_show 为 True 时才有意义
- `max_show_label` (str) 最大值的标签名，默认不显示，只有 max_show 为 True 时才有意义
- `max_show_color` (str / tuple) 最大值符号的颜色，默认为红色，只有 max_show 为 True 时才有意义
- `max_show_size`  (int) 最大值符号的大小，默认为 20，只有 max_show 为 True 时才有意义
- `max_show_text` (bool) 最大值标出，默认不显示，只有 max_show 为 True 时才有意义
- `min_show`  (bool) 是否显示最小值，默认为 False
- `min_show_marker` (str) 最小值的标记符号，只有 min_show 为 True 时才有意义
- `min_show_label` (str) 最小值的标签名，默认不显示，只有 min_show 为 True 时才有意义
- `min_show_color` (str / tuple) 最小值符号的颜色，默认为绿色，只有 min_show 为 True 时才有意义
- `min_show_size` (int) 最小值符号的大小，默认为 20，只有 min_show为True时才有意义
- `min_show_text` (bool) 最小值标出，默认不显示，只有 max_show 为 True 时才有意义

### [plot_scatter](examples/plot_scatter.py) · 观测散点

QQ 样本 · TQ 有序 ｜ [图](examples/images/plot_scatter.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|data_df|<code>None</code>|单张数据表|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|image_title|<code>''</code>|图上方标题|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|show_in_one|<code>None</code>|多组数据共用一幅图，背景工具中表示手动给范围|
|width_height|<code>None</code>|画布宽和高，单位英寸|
|show_grid|<code>None</code>|是否显示网格|
|alpha|<code>None</code>|不透明度，0 全透明，1 不透明|
|show_label|<code>None</code>|是否显示系列图例|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|x_min|<code>None</code>|横轴下限|
|x_max|<code>None</code>|横轴上限|
|y_min|<code>None</code>|纵轴下限|
|y_max|<code>None</code>|纵轴上限|
|background_color|<code>None</code>|渐变色图名称|
|background_transparency|<code>None</code>|背景不透明度|
|point_color|<code>None</code>|点的主色|
|point_style|<code>None</code>|(str) 最上方散点的风格，即 scatter 图像散点的风格，默认为点状|
|point_size|<code>None</code>|散点面积，单位 pt²|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `custom_xticks` (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
- `custom_yticks` (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
- `x_rotation` (float) X 轴刻度旋转的角度
- `y_rotation` (float) Y 轴刻度旋转的角度
- `invert_x` (bool) 反转 X 轴，默认为 False
- `invert_y` (bool) 反转 Y 轴，默认为 False
- `target_index` (int / list) 标注点 list，或 int (为索引)
- `annotate_text` (str / list) 标注文字 list，或 str，只有在 target_index 存在的情况下才有意义，
- `face_colors` (tuple / list) 散点的外圈颜色，透明色为 'none'
- `edge_colors` (tuple / list) 散点的内部颜色，透明色为 'none'
- `x_marker_range` (tuple) 以 X 轴区域标记，可接受 list 和 tuple，当为 list 时表示闭区间，当为 tuple 时表示开区间
- `x_marker` (str) 以 X 轴区域标记时的标记符号，只有当 x_marker_range 被赋值时才有意义
- `x_marker_color` (str / tuple) 以 X 轴区域标记时的颜色，默认为红色，只有当 x_marker_range 被赋值时才有意义
- `x_marker_size` (int) 以 X 轴区域标记时的标记大小，只有当 x_marker_range 被赋值时才有意义
- `x_marker_interval` (int) 对于以 X 轴区域标记，每几个点标记一个，默认为 1 表示全标记，
- `y_marker_range` (tuple) Y 轴区域标记，可接受 list 和 tuple，当为 list 时表示闭区间，当为 tuple 时表示开区间
- `y_marker` (str) 以y轴区域标记时的标记符号，只有当 y_marker_range 被赋值时才有意义
- `y_marker_color` (str / tuple) 以 Y 轴区域标记时的颜色，默认为蓝色，只有当 y_marker_range 被赋值时才有意义
- `y_marker_size` (int) 以 Y 轴区域标记时的标记大小，只有当 y_marker_range 被赋值时才有意义
- `y_marker_interval` (int) 对于以 Y 轴区域标记，每几个点标记一个，默认为 1 表示全标记，
- `expression` (str) 表达式，用以表达式标记
- `expression_marker` (str) 表达式标记时的符号，只有当 expression 被赋值时才有意义
- `expression_marker_color` (str / tuple) 以表达式记时的颜色，默认为绿色，只有当 expression 被赋值时才有意义
- `expression_marker_size` (int) 以表达式标记时的标记大小，只有当 expression 被赋值时才有意义
- `expression_marker_interval` (int) 对于以表达式标记，每几个点标记一个，默认为 1 表示全标记，
- `max_show`  (bool) 是否显示最大值，默认为 False
- `max_show_marker` (str) 最大值的标记符号，只有 max_show 为 True 时才有意义
- `max_show_label` (str) 最大值的标签名，默认不显示，只有 max_show 为 True 时才有意义
- `max_show_color` (str / tuple) 最大值符号的颜色，默认为红色，只有 max_show 为 True 时才有意义
- `max_show_size`  (int) 最大值符号的大小，默认为 20，只有 max_show 为 True 时才有意义
- `max_show_text` (bool) 最大值标出，默认不显示，只有 max_show 为 True 时才有意义
- `min_show`  (bool) 是否显示最小值，默认为 False
- `min_show_marker` (str) 最小值的标记符号，只有 min_show 为 True 时才有意义
- `min_show_label` (str) 最小值的标签名，默认不显示，只有 min_show 为 True 时才有意义
- `min_show_color` (str / tuple) 最小值符号的颜色，默认为绿色，只有 min_show 为 True 时才有意义
- `min_show_size` (int) 最小值符号的大小，默认为 20，只有 min_show为True时才有意义
- `min_show_text` (bool) 最小值标出，默认不显示，只有 max_show 为 True 时才有意义

### [plot_function](examples/plot_function.py) · 阻尼振荡

- 生成 ｜ [图](examples/images/plot_function.png)

|参数|默认值|用途|
|---|---|---|
|function|<code>None</code>|接受数组并返回等长数组的函数|
|x_range|<code>None</code>|自变量的区间|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `dpi` (int) 保存图片的精度，默认为 600
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `show_grid` (bool) 是否绘制网格，默认为 True
- `show_legend` (bool) 是否绘制图例，默认为 True
- `x_min` (float) 横坐标的最小值
- `x_max` (float) 横坐标的最大值
- `y_min` (float) 纵坐标的最小值
- `y_max` (float) 纵坐标的最大值
- `custom_xticks` (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
- `custom_yticks` (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度
- `background_color` (str) 背景色，默认无背景
- `background_transparency` (float) 背景色的透明度，只有存在背景色时才有意义，默认为 0.15

## 分组统计

### [plot_box](examples/plot_box.py) · 分组箱线

Q 样本 · CQ 分组 ｜ [图](examples/images/plot_box.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_grid|<code>True</code>|是否显示网格|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

### [plot_violin](examples/plot_violin.py) · 分组小提琴

Q 样本 · CQ 分组 ｜ [图](examples/images/plot_violin.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_grid|<code>True</code>|是否显示网格|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|show_line|<code>False</code>|(bool) 显示连接线|
|width|<code>0.6</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

### [plot_bars](examples/plot_bars.py) · 系列对比

CQ 汇总 · CCQ 汇总 ｜ [图](examples/images/plot_bars.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_line|<code>False</code>|(bool/float) 是否显示水平线，为 True 时显示均值，为 float 时为该值，默认为 False|
|show_label|<code>False</code>|是否显示系列图例|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|bar_width|<code>0.15</code>|柱宽，使用横轴数据单位|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值
- `custom_xticks` (list) 自定义 X 轴刻度
- `custom_yticks` (list) 自定义 Y 轴刻度
- `custom_legend` (list) 自定义注释，只有 show_label == True 时才有意义
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

### [plot_pie](examples/plot_pie.py) · 样本组成

CQ 汇总 ｜ [图](examples/images/plot_pie.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|labels|<code>None</code>|与数据按位置对应的类别名称|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|explode|<code>None</code>|(list) 第几部分突出，突出多少，如 (0.2, 0, 0, 0) 表示第一部分突出 0.2，长度需要写数值个数一致|
|show_number|<code>True</code>|(str) 是否显示数值，默认为显示两位小数 '%1.2f%%'|
|startangle|<code>None</code>|第一个扇区起始角度，单位度|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `pctdistance` (float) 调整数值（autopct）的位置，默认 0.7 表示更靠近饼图中心
- `labeldistance` (float) 调整标签（labels）位置，默认 1.1

### [plot_scatter_category](examples/plot_scatter_category.py) · 分类散点

CQQ 分组 ｜ [图](examples/images/plot_scatter_category.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|draw_ellipse|<code>True</code>|是否绘制各类的分布椭圆|
|std|<code>2</code>|正态分布标准差|
|margin_ratio|<code>0.1</code>|(float) 数据距边界比例|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|width_height|<code>(6, 4.5)</code>|画布宽和高，单位英寸|
|category|<code>None</code>|分类列名|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|show_result|<code>True</code>|是否向终端打印详细统计结果|
|show_legend|<code>True</code>|是否显示图例|
|show_figure|<code>True</code>|是否弹出图像|
|x_col|<code>None</code>|(str) x 轴列名，默认取数值列的第一列|
|y_col|<code>None</code>|(str) y 轴列名，默认取数值列的第二列|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值

### [plot_scatter_mark_index](examples/plot_scatter_mark_index.py) · 样本编号

CQQ 分组 ｜ [图](examples/images/plot_scatter_mark_index.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|draw_ellipse|<code>True</code>|是否绘制各类的分布椭圆|
|std|<code>2</code>|正态分布标准差|
|margin_ratio|<code>0.1</code>|(float) 数据距边界比例|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|width_height|<code>(24, 17)</code>|画布宽和高，单位英寸|
|category|<code>None</code>|分类列名|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|show_result|<code>True</code>|是否向终端打印详细统计结果|
|show_legend|<code>True</code>|是否显示图例|
|show_figure|<code>True</code>|是否弹出图像|
|x_col|<code>None</code>|(str) x 轴列名，默认取数值列的第一列|
|y_col|<code>None</code>|(str) y 轴列名，默认取数值列的第二列|
|index|<code>None</code>|用于标注的编号列|
|index_size|<code>None</code>|编号字号，单位 pt|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值

## 分布图与矩阵

### [plot_2d_histogram](examples/plot_2d_histogram.py) · 二维频数

QQ 样本 ｜ [图](examples/images/plot_2d_histogram.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|bar_label|<code>None</code>|色条的量名与单位|
|bins|<code>20</code>|分箱数、边界或分箱算法|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|limit_value|<code>0.5</code>|(float) 数值低于此值时会显示白色，默认为 0.5 表示无值时|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `width_height` (tuple) 图片的宽度和高度，默认为 (6.5, 5)
- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值
- `custom_xticks` (list) 自定义 X 轴刻度
- `custom_yticks` (list) 自定义 Y 轴刻度
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

### [plot_qq](examples/plot_qq.py) · 正态分位比较

Q 样本 ｜ [图](examples/images/plot_qq.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|column_index|<code>1</code>|从零开始的数值列位置|
|color_dot|<code>None</code>|(str / tuple) 散点的颜色，默认为蓝色，'#0000FF'|
|color_line|<code>None</code>|(str / tuple) 散点的颜色，默认为红色，'#FF0000'|
|markersize|<code>8</code>|(float) 散点的大小，默认为8|
|linewidth|<code>2</code>|图形主体的线宽，单位 pt|
|show_label|<code>True</code>|是否显示系列图例|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值
- `custom_xticks` (list) 自定义 X 轴刻度
- `custom_yticks` (list) 自定义 Y 轴刻度
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

### [plot_heatmap](examples/plot_heatmap.py) · 测量矩阵

CCQ 汇总 · QQ+ 矩阵 ｜ [图](examples/images/plot_heatmap.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|display_digit|<code>True</code>|是否在热力图单元内显示数值|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `custom_xticks` (list) 自定义 X 轴刻度
- `custom_yticks` (list) 自定义 Y 轴刻度
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度
- `cbar` (bool) 是否显示色条
- `cbar_interval` (float) 色条数值的显示间隔
- `vmin` (float) 色条的最小值
- `vmax` (float) 色条的最大值
- `text_mapping` (dict) 数字与其它文本的映射，比 display_digit 优先度更高，默认为无映射
- `txt_format` (str) 方框中的内容的显示格式，'data_dic' 表示整数，'.2f' 表示小数点后两位有效数字，默认为不改变

### [plot_ridge](examples/plot_ridge.py) · 组间密度

CQ 分组 ｜ [图](examples/images/plot_ridge.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|bar_label|<code>None</code>|色条的量名与单位|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|overlap|<code>1</code>|控制山脊高度与重叠程度|
|show_bar|<code>True</code>|是否显示色条|
|custom_order|<code>None</code>|(list) 自定义显示山脊的顺序，从上至下|
|bar_ticks|<code>None</code>|(list / tuple) 自定义色条刻度标签，只有 show_bar == True 时才有意义|
|x_range|<code>None</code>|自变量的区间|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `width_height` (tuple) 图片的宽度和高度，默认为 (6.5, 5)
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴和色条刻度的旋转角度

### [plot_distribution](examples/plot_distribution.py) · 样本分布

Q 样本 ｜ [图](examples/images/plot_distribution.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|density|<code>True</code>|概率密度开关，流线图中为布线密度|
|bins|<code>'auto'</code>|分箱数、边界或分箱算法|
|color_data|<code>None</code>|(str / tuple) 原数据绘制成的线的颜色，默认为天蓝色 ('#87CEEB')|
|color_kde|<code>None</code>|(str / tuple) 核密度曲线的颜色，默认为深蓝色 ('#00008B')，只有 density == True 时才有意义|
|color_normal|<code>None</code>|(str / tuple) 正太分布曲线的颜色，默认为红色 ('#FF0000')，只有 density == True 时才有意义|
|show_label|<code>True</code>|是否显示系列图例|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为 True
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴和色条刻度的旋转角度

### [plot_jointdistribution](examples/plot_jointdistribution.py) · 联合分布

CQQ 分组 ｜ [图](examples/images/plot_jointdistribution.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|x_input|<code>0</code>|(int) 使用的 X 轴数据在第几列，默认为第一列，0|
|y_input|<code>1</code>|(int) 使用的 Y 轴数据在第几列，默认为第二列，1|
|category|<code>None</code>|分类列名|
|kind|<code>'scatter'</code>|联合分布的中心图型|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|show_legend|<code>True</code>|是否显示图例|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

## 降维与聚类

### [pca_analysis](examples/pca_analysis.py) · 主成分得分

CQQ+ 矩阵 ｜ [图](examples/images/pca_analysis.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|draw_ellipse|<code>True</code>|是否绘制各类的分布椭圆|
|std|<code>2</code>|正态分布标准差|
|margin_ratio|<code>0.1</code>|(float) 数据距边界的比例，该值需要介于 0 至 1 之间，默认为 0.1|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|width_height|<code>(6, 4.5)</code>|画布宽和高，单位英寸|
|category|<code>None</code>|分类列名|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|show_result|<code>True</code>|是否向终端打印详细统计结果|
|show_legend|<code>True</code>|是否显示图例|
|show_figure|<code>True</code>|是否弹出图像|
|loadings_analysis|<code>False</code>|(bool) 是否一同绘制载荷图，使用的参数为默认值，默认为 False|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值

### [pca_loadings](examples/pca_loadings.py) · 主成分载荷

CQQ+ 矩阵 ｜ [图](examples/images/pca_loadings.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|margin_ratio|<code>0.1</code>|(float) 数据距边界的比例，该值需要介于 0 至 1 之间，默认为 0.1|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|width_height|<code>(6, 4.5)</code>|画布宽和高，单位英寸|
|category|<code>None</code>|分类列名|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|show_result|<code>True</code>|是否向终端打印详细统计结果|
|show_legend|<code>True</code>|是否显示图例|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值

### [dendrogram_clustering](examples/dendrogram_clustering.py) · 层次聚类树

QQ+ 矩阵 ｜ [图](examples/images/dendrogram_clustering.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|method|<code>'ward'</code>|相关系数或聚类的计算方法|
|metric|<code>'euclidean'</code>|(str) 参数定义了距离度量方式，即在计算样本之间的相似度时使用的度量标准，默认为 'euclidean'。常见的度量方式包括：|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|width_height|<code>(6, 4.5)</code>|画布宽和高，单位英寸|
|threshold|<code>0.7</code>|密度截断值，帕累托图中为累计百分数|
|above_color|<code>'b'</code>|(str / tuple) 最上方树杈的颜色|
|p|<code>None</code>|(int) 横坐标，即叶子节点的个数，默认为 None，表示不限制|
|hide_x|<code>True</code>|是否隐藏树叶样本编号|
|tree_linewidth|<code>2</code>|(int / float) 树杈的粗线，默认为 2|
|axes_linewidth|<code>3</code>|(int / float) 边框的粗线，默认为 3|
|show_result|<code>True</code>|是否向终端打印详细统计结果|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `x_label` (str) X 轴的标题
- `y_label` (str) Y 轴的标题
- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值
- `hide_top` (bool) 隐藏上框，默认为 True
- `hide_bottom` (bool) 隐藏下框，默认为 True
- `hide_left` (bool) 隐藏左框，默认为 False
- `hide_right` (bool) 隐藏右框，默认为 True

### [agglomerative_clustering](examples/agglomerative_clustering.py) · 凝聚聚类

QQ+ 矩阵 ｜ [图](examples/images/agglomerative_clustering.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|method|<code>'ward'</code>|相关系数或聚类的计算方法|
|metric|<code>'euclidean'</code>|(str) 参数定义了距离度量方式，即在计算样本之间的相似度时使用的度量标准，默认为 'euclidean'。常见的度量方式包括：|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|width_height|<code>(6, 4.5)</code>|画布宽和高，单位英寸|
|n_clusters|<code>2</code>|聚类数量|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|point_style|<code>'o'</code>|(str) 最上方散点的风格，即 scatter 图像散点的风格，默认为点状|
|point_size|<code>3</code>|散点面积，单位 pt²|
|show_result|<code>True</code>|是否向终端打印详细统计结果|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `x_label` (str) X 轴的标题
- `y_label` (str) Y 轴的标题
- `x_min` (float) X 轴最小值
- `x_max` (float) X 轴最大值
- `y_min` (float) Y 轴最小值
- `y_max` (float) Y 轴最大值
- `hide_top` (bool) 隐藏上框，默认为 False
- `hide_bottom` (bool) 隐藏下框，默认为 False
- `hide_left` (bool) 隐藏左框，默认为 False
- `hide_right` (bool) 隐藏右框，默认为 False

## 峰值与平台

### [peak_deconvolution](examples/peak_deconvolution.py) · 双峰分量

QQ 有序 ｜ [图](examples/images/peak_deconvolution.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_legend|<code>False</code>|是否显示图例|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|standard_dic|<code>None</code>|(dict) 标准曲线，如被赋值则在此曲线基础上进行卷积曲线绘制|
|deconvolution|<code>None</code>|各高斯分量中心的横坐标|
|area|<code>None</code>|峰宽控制量，除以峰高得到高斯标准差|
|high|<code>None</code>|各高斯分量峰高|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

### [get_peak](examples/get_peak.py) · 上升段峰值

QQ 有序 ｜ [图](examples/images/get_peak.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|x_threshold|<code>0.05</code>|水平跨度阈值，峰值使用样本比例，平台使用横轴单位|
|y_threshold|<code>0.1</code>|振幅相对阈值|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [find_data_peaks](examples/find_data_peaks.py) · 显著峰位

QQ 有序 ｜ [图](examples/images/find_data_peaks.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|height|<code>None</code>|条形高度，使用类别间距单位|
|distance|<code>None</code>|两个峰的最小样本间距|
|threshold|<code>None</code>|密度截断值，帕累托图中为累计百分数|
|prominence|<code>None</code>|最小峰突出度|
|width|<code>None</code>|图元宽度，圆环用半径比例，柱图用分类间距单位|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

### [get_plateau](examples/get_plateau.py) · 稳定区间

QQ 有序 ｜ [图](examples/images/get_plateau.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|x_threshold|<code>0.2</code>|水平跨度阈值，峰值使用样本比例，平台使用横轴单位|
|y_threshold|<code>0.05</code>|振幅相对阈值|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

## 地图

### [plot_map](examples/plot_map.py) · 合成地形

QQQ 空间 ｜ [旧版示意图](examples/images/plot_map.png) ｜ [科研图层协议与可运行示例](docs/MAPS.md)

|参数|默认值|用途|
|---|---|---|
|map_path|<code>None</code>|(str) 地图库的基础路径|
|map_tif|<code>None</code>|北向上的二维高程矩阵或 GeoTIFF 路径|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|lon_range|<code>(73, 135)</code>|左右经度范围|
|lat_range|<code>(18, 54)</code>|上下纬度范围|
|map_width|<code>18</code>|地图宽度，单位英寸|
|color_strength|<code>1.5</code>|(float) Natural Earth 底图颜色增强强度，默认为 1.5；数值越大，饱和度和对比度越高、整体颜色越深|
|show_china_boundary|<code>False</code>|(bool) 是否使用黑色边界线显示中国大陆和 Taiwan，默认为 False|
|show_provinces|<code>False</code>|(bool) 是否显示中国省级行政区边界，默认为 False|
|show_coordinates|<code>False</code>|是否显示经纬度刻度|
|reinforce_rivers|<code>True</code>|旧模式是否加载河流矢量层|
|layers|None|非空图层列表。每层 source 必填，详见地图协议。以下均为仅限关键字的新选项|
|target_crs|EPSG:4326|输出 CRS。范围用 WGS84 度|
|clip|None|面文件、GeoDataFrame 或经纬度顶点|
|graticule|None|经纬网间隔，度|
|scale_bar|False|局部测地比例尺|
|north_arrow|False|真北箭头|
|avoid_labels|True|点名自动避让|
|inset|None|放大区域 lon_range、lat_range，可选 bounds|

## 分类评价

### [plot_confusion](examples/plot_confusion.py) · 分类结果

CC 配对 ｜ [图](examples/images/plot_confusion.png)

|参数|默认值|用途|
|---|---|---|
|y_true|<code>_empty</code>|按样本排列的真实标签|
|y_pred|<code>_empty</code>|按样本排列的预测类别|
|dataset_name|<code>'Dataset'</code>|标题里的数据集名称|
|labels|<code>None</code>|与数据按位置对应的类别名称|
|normalize|<code>None</code>|是否转为占比；混淆矩阵可选 true、pred、all|
|cmap|<code>'Blues'</code>|连续数值的颜色映射名称|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

### [plot_roc_curve](examples/plot_roc_curve.py) · 受试者工作特征

CQ 配对 ｜ [图](examples/images/plot_roc_curve.png)

|参数|默认值|用途|
|---|---|---|
|y_true|<code>_empty</code>|按样本排列的真实标签|
|y_score|<code>_empty</code>|正类分数或各类别分数矩阵|
|dataset_name|<code>'Dataset'</code>|标题里的数据集名称|
|classes|<code>None</code>|类别顺序，须与分数矩阵列对应|
|color_list|<code>None</code>|曲线颜色顺序|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

## 正态分布与颜色

### [get_point_normal](examples/get_point_normal.py) · 正态抽样

- 生成 ｜ [图](examples/images/get_point_normal.png)

|参数|默认值|用途|
|---|---|---|
|mean|<code>_empty</code>|是否标记平均值，正态图中为均值|
|std|<code>_empty</code>|正态分布标准差|
|number|<code>_empty</code>|抽样数量|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [calculate_std](examples/calculate_std.py) · 区间反推标准差

- 生成 ｜ [图](examples/images/calculate_std.png)

|参数|默认值|用途|
|---|---|---|
|interval_symmetric|<code>_empty</code>|关于零点对称的区间|
|probability|<code>_empty</code>|区间内目标概率|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [calculate_probability](examples/calculate_probability.py) · 正态区间概率

- 生成 ｜ [图](examples/images/calculate_probability.png)

|参数|默认值|用途|
|---|---|---|
|mean|<code>_empty</code>|是否标记平均值，正态图中为均值|
|interval|<code>_empty</code>|需要积分的区间|
|std|<code>_empty</code>|正态分布标准差|
|show|<code>True</code>|是否显示或生成图形，批处理建议在构造时设 show=False|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

### [find_most_color_pixel](examples/find_most_color_pixel.py) · 主色提取

- 图像 ｜ [图](examples/images/find_most_color_pixel.png)

|参数|默认值|用途|
|---|---|---|
|image_path|<code>_empty</code>|图片文件或可读的图片字节流|
|print_details|<code>True</code>|是否打印 RGB 与十六进制色值|
|show_image|<code>True</code>|(bool) 是否绘制色块，默认为 True|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|

## 拟合

### [polynomial_fitting](examples/polynomial_fitting.py) · 二次拟合

QQ 样本 ｜ [图](examples/images/polynomial_fitting.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|degree|<code>3</code>|多项式的最高次数|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_legend|<code>True</code>|是否显示图例|
|show_grid|<code>False</code>|是否显示网格|
|show_formula|<code>True</code>|是否打印拟合公式|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

### [univariate_fitting](examples/univariate_fitting.py) · 指数衰减拟合

QQ 样本 ｜ [图](examples/images/univariate_fitting.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|function_model|<code>None</code>|首个参数为自变量、其后为待估参数的函数|
|lower|<code>None</code>|区间下端点，使用原始量纲|
|upper|<code>None</code>|区间上端点，使用原始量纲|
|p0|<code>None</code>|优化参数的初始猜测|
|evaluation|<code>1000</code>|(int) 进行拟合的次数，数值越大则进行拟合次数越多，时间也越长，默认为 1000 次|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_legend|<code>True</code>|是否显示图例|
|show_grid|<code>False</code>|是否显示网格|
|show_parameter|<code>True</code>|是否打印拟合参数|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度
- `ftol` (float) 是相对误差容忍度，用于确定函数值（即拟合的目标函数）的变化量
- `xtol` (float) 是相对于自变量的容忍度。它决定了算法在自变量（即拟合参数）的变化上的敏感度

### [fitting_functional_after_fetching](examples/fitting_functional_after_fetching.py) · 均值拟合

QQ 重复 ｜ [图](examples/images/fitting_functional_after_fetching.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|function_model|<code>None</code>|首个参数为自变量、其后为待估参数的函数|
|fetching_method|<code>'mean'</code>|聚合重复观测的方法|
|box_pattern|<code>None</code>|(str) 绘制箱类图，默认为不绘制箱类图|
|lower|<code>None</code>|区间下端点，使用原始量纲|
|upper|<code>None</code>|区间上端点，使用原始量纲|
|p0|<code>None</code>|优化参数的初始猜测|
|evaluation|<code>1000</code>|(int) 进行拟合的次数，数值越大则进行拟合次数越多，时间也越长，默认为 1000 次|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_legend|<code>True</code>|是否显示图例|
|show_grid|<code>False</code>|是否显示网格|
|show_parameter|<code>True</code>|是否打印拟合参数|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_min` (float) 横坐标的最小值
- `x_max` (float) 横坐标的最大值
- `y_min` (float) 纵坐标的最小值
- `y_max` (float) 纵坐标的最大值
- `custom_xticks` (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
- `custom_yticks` (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度
- `background_color` (str) 背景色，默认无背景
- `background_transparency` (float) 背景色的透明度，只有存在背景色时才有意义，默认为 0.15
- `ftol` (float) 是相对误差容忍度，用于确定函数值（即拟合的目标函数）的变化量
- `xtol` (float) 是相对于自变量的容忍度。它决定了算法在自变量（即拟合参数）的变化上的敏感度

### [fitting_multiple_functional_after_fetching](examples/fitting_multiple_functional_after_fetching.py) · 分组均值拟合

CQQ 重复 ｜ [图](examples/images/fitting_multiple_functional_after_fetching.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|function_model|<code>None</code>|首个参数为自变量、其后为待估参数的函数|
|fetching_method|<code>'mean'</code>|聚合重复观测的方法|
|box_pattern|<code>None</code>|(str) 绘制箱类图，默认为不绘制箱类图|
|lower|<code>None</code>|区间下端点，使用原始量纲|
|upper|<code>None</code>|区间上端点，使用原始量纲|
|p0|<code>None</code>|优化参数的初始猜测|
|evaluation|<code>1000</code>|(int) 进行拟合的次数，数值越大则进行拟合次数越多，时间也越长，默认为 1000 次|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|show_legend|<code>True</code>|是否显示图例|
|show_grid|<code>False</code>|是否显示网格|
|show_parameter|<code>True</code>|是否打印拟合参数|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_min` (float) 横坐标的最小值
- `x_max` (float) 横坐标的最大值
- `y_min` (float) 纵坐标的最小值
- `y_max` (float) 纵坐标的最大值
- `custom_xticks` (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
- `custom_yticks` (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度
- `background_color` (str) 背景色，默认无背景
- `background_transparency` (float) 背景色的透明度，只有存在背景色时才有意义，默认为 0.15
- `ftol` (float) 是相对误差容忍度，用于确定函数值（即拟合的目标函数）的变化量
- `xtol` (float) 是相对于自变量的容忍度。它决定了算法在自变量（即拟合参数）的变化上的敏感度

### [fitting_multiple_functional](examples/fitting_multiple_functional.py) · 多系列直线拟合

CQQ 有序 ｜ [图](examples/images/fitting_multiple_functional.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|function_model|<code>None</code>|首个参数为自变量、其后为待估参数的函数|
|lower|<code>None</code>|区间下端点，使用原始量纲|
|upper|<code>None</code>|区间上端点，使用原始量纲|
|p0|<code>None</code>|优化参数的初始猜测|
|evaluation|<code>1000</code>|(int) 进行拟合的次数，数值越大则进行拟合次数越多，时间也越长，默认为 1000 次|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|content_list|<code>None</code>|(list) legend() 显示的名称，如果不想显示某条曲线，则将其命名为 None，默认为原数据的 row 索引|
|x_list|<code>None</code>|(list) 曲线的公共横坐标，默认为原数据的列名|
|add_zero|<code>False</code>|(bool) 在第一个数据前加 (0, 0)，默认为 False|
|show_legend|<code>True</code>|是否显示图例|
|show_grid|<code>False</code>|是否显示网格|
|show_parameter|<code>True</code>|是否打印拟合参数|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_min` (float) 横坐标的最小值
- `x_max` (float) 横坐标的最大值
- `y_min` (float) 纵坐标的最小值
- `y_max` (float) 纵坐标的最大值
- `custom_xticks` (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
- `custom_yticks` (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度
- `background_color` (str) 背景色，默认无背景
- `background_transparency` (float) 背景色的透明度，只有存在背景色时才有意义，默认为 0.15
- `ftol` (float) 是相对误差容忍度，用于确定函数值（即拟合的目标函数）的变化量
- `xtol` (float) 是相对于自变量的容忍度。它决定了算法在自变量（即拟合参数）的变化上的敏感度

### [fitting_multiple_according_model](examples/fitting_multiple_according_model.py) · 多系列回归

CQQ 有序 ｜ [图](examples/images/fitting_multiple_according_model.png)

|参数|默认值|用途|
|---|---|---|
|data_dic|<code>None</code>|标题到 DataFrame 的映射，省略时使用实例数据|
|save_path|<code>True</code>|保存目录或布尔开关，True 使用实例设置|
|dpi|<code>600</code>|保存分辨率，单位为每英寸像素数|
|x_label|<code>None</code>|横轴量名与单位|
|y_label|<code>None</code>|纵轴量名与单位|
|fitting_method|<code>'polynomial'</code>|拟合方法名称|
|content_list|<code>None</code>|(list) legend() 显示的名称，如果不想显示某条曲线，则将其命名为 None，默认为原数据的 row 索引|
|x_list|<code>None</code>|(list) 曲线的公共横坐标，默认为原数据的列名|
|add_zero|<code>False</code>|(bool) 在第一个数据前加 (0, 0)，默认为不添加|
|x_start|<code>None</code>|(float) 预测曲线的起始点|
|x_end|<code>None</code>|(float) 预测曲线的终点|
|show_legend|<code>False</code>|是否显示图例|
|show_grid|<code>True</code>|是否显示网格|
|show_parameter|<code>True</code>|是否打印拟合参数|
|colors|<code>None</code>|系列颜色或色图，按具体图型指定|
|kwargs|<code>可选</code>|附加关键字，详见方法文档|

- `title` (str) 图片的标题，为 True 时为 title，为 str 类型时为其值，默认为无标题
- `width_height` (tuple) 图片的宽度和高度，默认为 (6, 4.5)
- `x_min` (float) 横坐标的最小值
- `x_max` (float) 横坐标的最大值
- `y_min` (float) 纵坐标的最小值
- `y_max` (float) 纵坐标的最大值
- `custom_xticks` (list) 横坐标的标点，如想不显示，可以 custom_xticks = []
- `custom_yticks` (list) 纵坐标的标点，如想不显示，可以 custom_yticks = []
- `x_rotation` (float) X 轴刻度的旋转角度
- `y_rotation` (float) Y 轴刻度的旋转角度

## 辅助工具

### [change_imshow](examples/change_imshow.py) · 已有图添加渐变

- 图像 ｜ [图](examples/images/change_imshow.png)

|参数|默认值|用途|
|---|---|---|
|background_color|<code>_empty</code>|渐变色图名称|
|background_transparency|<code>_empty</code>|背景不透明度|
|show_in_one|<code>False</code>|多组数据共用一幅图，背景工具中表示手动给范围|
|x_min|<code>None</code>|横轴下限|
|x_max|<code>None</code>|横轴上限|
|y_min|<code>None</code>|纵轴下限|
|y_max|<code>None</code>|纵轴上限|


## 新增趋势和比较

### [plot_area](examples/plot_area.py) · 偏差面积图

x 与 y 是一一对应的有序观测。baseline 默认为 0，positive 和 negative 分别为基线两侧填色。alpha 默认 0.4，linewidth 默认 1.6 pt。交点线性插值。width_height 默认为 (8, 4.5) 英寸。

### [plot_slope](examples/plot_slope.py) · 两期斜率图

labels、before、after 长度相同。stages 默认为前、后，increase 与 decrease 控制方向配色，marker 默认为 o，linewidth 默认为 1.8 pt，fmt 默认为 "{:g}"。width_height 默认为 (7, 4.5) 英寸。数值过于接近时请增高画布或分图。

两种方法均默认 save_path=True、dpi=600，保存目录和分辨率可由实例与 Style.export 统一配置。

## 期刊图型

[完整流程与统计定义](docs/JOURNAL.md)

### [plot_shap_summary](examples/plot_shap_summary.py) · SHAP 特征重要性总览图

[预览](examples/images/plot_shap_summary.png)

|参数|默认值|用途|
|---|---|---|
|features|必填|原始特征矩阵|
|shap_values|必填|同行同列的 SHAP 贡献|
|columns|None|特征名，默认读取表头|
|sort|True|按平均绝对贡献降序|
|point_area|14|点面积 pt²|
|alpha|0.78|透明度参数，1 为不透明|
|colormap|coolwarm|色带名称|
|colorbar_label|Feature value|色标标题|
|line_width|1|线宽 pt|
|width_height|[9, 5.5]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|保存分辨率|

### [plot_interaction_matrix](examples/plot_interaction_matrix.py) · 交互作用强度气泡图

[预览](examples/images/plot_interaction_matrix.png)

|参数|默认值|用途|
|---|---|---|
|values|必填|对称非负强度矩阵，或逐样本对称交互张量|
|columns|None|特征名称|
|max_point_area|900|最强交互的气泡面积，单位 pt²|
|colormap|YlGnBu|色带名称|
|colorbar_label|Mean |interaction||色标标题|
|show_values|True|显示数值|
|fmt|{:.2f}|数值格式|
|width_height|[8, 6]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|保存分辨率|

### [plot_dependence](examples/plot_dependence.py) · 单特征依赖图

[预览](examples/images/plot_dependence.png)

|参数|默认值|用途|
|---|---|---|
|x|必填|特征原值|
|y|必填|对应的模型贡献|
|color_values|None|同一样本的另一特征|
|colormap|viridis|色带名称|
|colorbar_label||色标标题|
|point_area|26|点面积 pt²|
|alpha|0.72|透明度参数，1 为不透明|
|bins|0|分箱数，0 关闭，空箱断线|
|line_color|#253954|线条颜色|
|line_width|2|线宽 pt|
|width_height|[8, 5]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|保存分辨率|

### [plot_upset](examples/plot_upset.py) · UpSet 集合交集图

[预览](examples/images/plot_upset.png)

|参数|默认值|用途|
|---|---|---|
|values|必填|对象乘集合的 0/1 或布尔矩阵|
|columns|None|集合名称，默认采用表头或编号|
|sort|False|按交集大小降序排列，默认保留首次出现顺序|
|show_values|True|显示各组合的对象数|
|point_area|78|点面积 pt²|
|line_width|2|线宽 pt|
|bar_width|0.65|相对柱宽|
|neutral_color|#d9e3e7|未加入集合的圆点颜色|
|width_height|[9, 5.4]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|保存分辨率|

### [plot_volcano](examples/plot_volcano.py) · 差异分析火山图

[预览](examples/images/plot_volcano.png)

|参数|默认值|用途|
|---|---|---|
|effect|必填|有符号效应量，通常为 log2 倍数变化|
|p_values|必填|原始或校正后的 P 值，须在轴标题注明|
|labels|None|每点一个标签，空字符串跳过|
|effect_threshold|1|效应绝对值下限|
|p_threshold|0.05|P 值上限|
|point_area|22|点面积 pt²|
|alpha|0.72|透明度参数，1 为不透明|
|line_width|1|线宽 pt|
|line_style|--|线型|
|line_color|#83929d|线条颜色|
|neutral_color|#bfcbd0|未同时达到两项阈值的点色|
|width_height|[8, 5]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|保存分辨率|

### [plot_sankey](examples/plot_sankey.py) · 双列桑基图

[预览](examples/images/plot_sankey.png)

|参数|默认值|用途|
|---|---|---|
|source|必填|每条流的起点类别|
|target|必填|每条流的终点类别|
|values|必填|与流对应的正权重，相同路径相加|
|gap|0.035|节点间距相对于总流量高度的比例|
|node_width|0.025|节点宽度相对于流带跨度的比例|
|alpha|0.48|透明度参数，1 为不透明|
|show_values|True|在节点旁显示总量|
|width_height|[9, 5]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|保存分辨率|

### [plot_manhattan](examples/plot_manhattan.py) · 曼哈顿图

[预览](examples/images/plot_manhattan.png)

|参数|默认值|用途|
|---|---|---|
|groups|必填|每个点的区段|
|positions|必填|段内位置，非负|
|p_values|必填|概率，范围 (0,1]|
|labels|None|每点标签，空字符串略过|
|p_threshold|0.05|参考线对应的概率，调用方决定校正方式|
|point_area|15|点面积，pt²|
|alpha|0.72|点不透明度|
|line_color|#bd493e|阈值线与显著点颜色|
|line_width|1.2|阈值线宽|
|line_style|--|阈值线型|
|width_height|[10, 4.8]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|分辨率|

### [plot_polar_heatmap](examples/plot_polar_heatmap.py) · 极坐标热图

[预览](examples/images/plot_polar_heatmap.png)

|参数|默认值|用途|
|---|---|---|
|values|必填|数值矩阵|
|rows|None|各圈名称|
|columns|None|扇区名称|
|colormap|viridis|色带名称|
|colorbar_label||颜色条标题|
|colorbar_min|None|色标下限|
|colorbar_max|None|色标上限|
|gap|48|留给行名的开口角度，度|
|line_width|0.8|单元格分隔线宽，pt|
|width_height|[8, 6.5]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|分辨率|

### [plot_nested_circles](examples/plot_nested_circles.py) · 嵌套圆形图

[预览](examples/images/plot_nested_circles.png)

|参数|默认值|用途|
|---|---|---|
|groups|必填|每项所属的父类别|
|labels|必填|子项名称|
|values|必填|每项正数值|
|show_values|True|标注子项数值|
|alpha|0.85|子圆不透明度|
|line_width|1.3|外框线宽，pt|
|width_height|[9, 6]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|分辨率|

### [plot_network](examples/plot_network.py) · 节点链接网络图

[预览](examples/images/plot_network.png)

|参数|默认值|用途|
|---|---|---|
|values|必填|对称权重矩阵，零表示无边，忽略对角线|
|labels|None|节点标签|
|groups|None|节点类别|
|positions|None|可选二维节点坐标|
|circular|False|按输入顺序绘制等角度环形色带及弧线|
|threshold|0|显示边的绝对权重下限|
|point_area|480|节点面积，pt²|
|line_width|3|最大线宽，pt|
|line_color|#268782|正边颜色|
|negative_color|#db694e|负边颜色|
|alpha|0.6|边不透明度|
|width_height|[7, 6]|画布英寸尺寸，别名 figure_size|
|save_path|True|保存目录或开关|
|dpi|600|分辨率|
