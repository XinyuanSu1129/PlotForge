# 图形质量检查

质量检查为**可选**步骤，不会自动移动图元或修改数据。对 PlotResult、Figure、Layout、Drawing、三维渲染结果 Render，以及原生 Matplotlib Figure 都支持。先完成图形/标注，调用 `check_quality`，按报告调整，再 `preview`、正式 `save`。

```python
import plotforge as pf
r = pf.line([1, 2, 3], [4, 9, 6])
r.add_text((2, 9), "峰值", offset=(2, 10), font_size=10)
report = r.check_quality(min_font_pt=8)
if not report["ok"]:
    for issue in report["issues"]:
        print(issue["code"], issue["severity"], issue["bbox_pt"], issue["suggestion"])
r.preview(dpi=120)
```

也可用 `pf.check_quality(r.figure)`；`r.audit()` 是对象方法的简写。多图 PlotResult 一次检查所有图。计算型结果没有图时 `status="not_applicable"`、`ok=None`。使用真实图元渲染坐标，而不是对图片做 OCR。

## 检查项

|code|默认严重度|含义|
|---|---|---|
|text_overlap|warning|可见文本框产生显著交叠；报告双方文字、位置和重叠比例|
|text_clipped|error|文字超出实际裁剪框（并非所有轴外文字）|
|canvas_overflow|error 或 warning|文字或图例超出当前物理画布；紧缩导出可能扩展画布时仅提示|
|small_font|warning|文本字号低于自定义阈值|
|legend_obstructs_data|warning|图例框与二维数据折线路径、散点中心或柱形矩形相交；报告各轴交点/图元数量|
|legend_text_overflow|warning|图例文字超出图例框|
|artist_canvas_overflow|error 或 warning|未启用裁剪的轮廓、箭头或线段伸出画布|

`bbox_pt=[x0,y0,x1,y1]` 使用物理点（pt），原点是画布左下、x 向右、y 向上。figure、axes 为从 0 开始的索引（包括色条、插图及子轴），无需从图像宽高反推。图级文字 axes 可为 null。报告为可直接 JSON 序列化的字典，含 `ok`、`status`、`checked`、`counts`、`issues`、`truncated`、`limitations`。默认有任一警告或错误时 `ok=False`。达到报告上限后仍统计问题总数。

## 参数

- `min_font_pt=8`：字号下限，论文一般可按版面调整；展示可以设更大。0 禁用该项。
- `overlap_ratio=.25`：交叠面积 / 较小文本框面积；0–1（不含0），较大值较保守。
- `tolerance_pt=1`：边界与交叠容差；忽略轻微接触。
- `check_legend=True`：检查图例框和对二维数据的潜在遮挡。
- `ignore=()`：忽略明确有意重叠的 Matplotlib Artist 或通过 register 注册的名称。忽略不存在的名称会报错。
- `ignore_codes=()`：忽略指定检查项，使用上表代码；支持字符串或序列。
- `max_issues=200`：报告最多保留的问题数量，counts 仍保留完整统计。
- `prepare=True`：在 Figure/Layout 等需要时执行与普通 preview 相同的样式准备；渲染计算最终布局。prepare=False 检查目前状态。不会自动修复或改动数据。
- `tight_export=None`：默认根据 PlotForge 导出方式（Layout 固定尺寸）判断超出画布的严重度。若后续手动更改 save 的 tight 参数，可显式覆盖为 True 或 False。原生 Matplotlib Figure 默认固定画布。

## 适用范围

- 文字框、图例框与路径交叠是几何近似：旋转文字框可能包含实际留白，标注引线和文字故意靠近数据是正常设计。因此警告需要人工或模型查看，不应自动删图。
- 默认不会把没开启裁剪的轴外标注误判为轴内裁切，也不会把超出数据范围但正常被轴裁剪的曲线判为错误。非矩形裁剪仅检查其外接框。
- 不检查点中心之外的实际散点形状、透明图例的真实不透明像素、复杂区域或三维深度遮挡。位图与嵌入的原图、Blender 渲染本身不能通过该几何方法识别嵌入文字；但其独立矢量标注可以检查。
- 该检查**不能保证图形美观、颜色对比度、实验数据正确或科研结论可靠**，也不代替最终视觉验收。

## 实际像素审阅

检查最终位图整体和局部细节、对照迭代导出，见 [机制插画与审阅](MECHANISM_REVIEW.md) 的 `pf.review_image`、`pf.compare_images`。这与上述自动几何检查互补，不自动判定美学或科研事实。


### 专项文字布局审阅

复杂机理图、流程图和高密度环图可另用 `pf.review_text_layout(fig, "text_review", dpi=300)`。该工具从实际 Agg 渲染提取每个文字图元的像素框和锚点，记录交叠面积、比例、文本及校对建议；输出独立的原始/标记预览和 JSON。默认忽略刻度；可排除有意交叠、检查轴外注释。`text_overlap` 与 `axes_overflow` 均是候选警告，固定画布/显式裁剪的包络越界是几何错误。不会自动改图、不把报告当成字形墨迹检测。详见[机制插画与审阅](MECHANISM_REVIEW.md#三文字布局专项反馈)。
