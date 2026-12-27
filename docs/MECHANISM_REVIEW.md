# 机制插画与最终渲染视觉审阅

[完整可运行示例](../examples/recipes/interface_mechanism_review.py) · [高清 PNG](../examples/images/interface_mechanism_review.png) · [SVG](../examples/images/interface_mechanism_review.svg) · [PDF](../examples/images/interface_mechanism_review.pdf)

![多层材料界面与湿润迁移示意](../examples/images/interface_mechanism_review.png)

PlotForge 原有 `Drawing` 支持分层剖面、颗粒纹理、显式曲线、锚点、照片透视贴图与局部放大；需要实际光照、表面材质、透视投影时使用 [三维 Scene](RENDERING.md)。逐步设计科学对象、空间关系、前后状态、局部反应、颜色编码和图注，比单纯增加图标或复杂度重要。此页增加三个独立矢量组件和最终位图审阅工具，不改变任何原有绘图接口。

## 一、轻量机制组件

```python
from plotforge import Drawing
from plotforge.drawing.mechanism import shaded_sphere, filament, curved_flow

d = Drawing(580, 320)
shaded_sphere(d, (130, 170), 54, color="#a96750", steps=36)
path = [(100, 220), (180, 290), (280, 100), (470, 210)]
filament(d, path, color="#8cbfd1", line_width=9, alpha=.55)
curved_flow(d, path, line_color="#347d88", line_width=1.8, arrow_size=12)
d.save("concept.png", dpi=360)
d.save("concept.svg")
```

- `shaded_sphere(d, center, radius, color=..., edge_color=None, steps=32, highlight=(-.32,.32), alpha=1)` 绘制近似柔和光照的圆球。center/radius 使用画布逻辑坐标，highlight 是长度不超过 1 的相对偏移向量；steps 为 8–96。默认不透明球，透明球按独立环面绘制而非叠加透明度；近似渐变并非真实折射/配位/晶相。返回可编辑图元列表。
- `filament(d, points, color=..., line_width=4, alpha=1, sheen=.45)` 用多层柔和描边画显式曲线，可表示纤维、胶结网络或液相通道；线宽采用 pt。points 为起点加 n 组三次贝塞尔控制点/终点（共 1+3n 项）；不求解物理网络拓扑、分子结构或孔隙率。
- `curved_flow(d, points, line_color=..., line_width=2.4, arrow_size=14, line_style="-", alpha=1)` 绘制同样的显式三次曲线路径箭头；箭头**只反映输入假设方向**，不计算传输通量。返回 FancyArrowPatch。
- 这些组件都支持当前 Drawing 的局部坐标和 `group`，可继续用原来的材料、图层、标注组件。科学插图必须明确示意、实测和假说的界限；实测晶体结构须输入可靠结构数据，不能以形似的球/棱柱冒充真实晶体。

## 二、模型视觉反馈：实际导出图 → 总览 → 局部放大 → 修改 → 复验

`check_quality` 返回文本交叠、图元超界等几何检查，不判断插画是否足够美观或是否表达清楚科学机制，也无法识别嵌入 PNG 里的文字。应当检查最终导出的高分辨率图片，而非只阅读代码或只看 1600 px 整体缩略图。

```python
import plotforge as pf

# 必须是真正准备使用的最终图片，不是仅用于草稿的降采样截图。
report = pf.review_image(
    "concept.png", "review_v1",
    regions={
        "颗粒与胶结膜": (.06, .20, .55, .60),
        "局部迁移通道": (.60, .20, .97, .80),
    },
)
print(report["overview"]["path"])
print(report["locations"])
for part in report["regions"]:
    print(part["id"], part["name"], part["bbox_px"], part["path"])
# 多模态模型实际打开 overview、locations 和原像素 region 图审阅；
# 在原脚本修改显色、布局和指向，不要把审阅拼版当作最终插图。

comparison = pf.compare_images("concept.png", "concept_v2.png", "review_compare",
    regions={"同一局部": (.60, .20, .97, .80)})
print(comparison["comparison"])
```

- `review_image(source, output_dir, regions=None, units="fraction", grid=(3,2), crop_size=960, overview_max_px=1600, sheet_tile_px=440, max_pixels=160_000_000, overwrite=False)`。
  - source 指单张静态位图路径。PNG 或已正确渲染的 JPEG/TIFF/WEBP 等。支持显示用 RGB/RGBA，16-bit 灰度；对于其他模式明确记录转换，浮点原始数据需先导出显示用位图。
  - regions 是区域名至 `(x0,y0,x1,y1)` 的映射（最多 36 区）；默认 fraction 为左上原点的归一化位置；设置 `units="pixel"` 直接传原图像素位置。坐标是半开区间，不依赖 Matplotlib 的坐标原点。默认从 grid 各格抽取 960 px 的代表性原尺寸窗口；**不是全图完整覆盖**。小图自动合并重复采样。
  - 输出 `overview.png`（干净总览缩略图）、`locations.png`（带编号定位框）、`region_01.png` 等源像素 PNG 裁片（不做插值或放大）、`contact_sheet.png`（缩略拼版）、`review.json`（源 SHA256、真实尺寸、坐标、路径、限制）。
  - 不改动原图，缺省拒绝覆盖已有审阅结果。超大图像按 max_pixels 拒绝；拼版像素限额 4500 万，防止本地内存异常。不以缩略拼版替代原图。
- `compare_images(before, after, output_dir, regions=None, grid=(3,2), crop_size=960, overview_max_px=1200, sheet_tile_px=440, max_pixels=160_000_000, overwrite=False)` 生成 before/after 各自的审阅目录以及比较拼版、JSON。按同一归一化范围截取对应区域，不执行图像配准，若两个版本布局不同，应重新选区并分别审阅。
- 返回中的 `automatic_verdict=None` 表示没有自动美学/正确性判定。模型若没有视觉能力，需要请人实际检查；调用工具本身不代表已经看过图片。

执行优秀案例（PNG/SVG/PDF 均生成；审阅输出另置，不污染 examples/images）：

```bash
python plotforge/examples/recipes/interface_mechanism_review.py --out figures --review-dir figures_review
```

推荐审阅顺序：整张图叙事是否明确 → 局部字、路径和层位是否可辨 → 是否有误导性的实测暗示 → 在投影尺寸实际检查 → 导出并核对文件。如要用在 PPT，将像素完整的原 PNG 或矢量文件插入，不对图片本体施加会导致渲染降质的特效。


## 三、文字布局专项反馈

对绘制脚本可访问的实际 Matplotlib/PlotForge 图形，渲染前先确保字体、字号及导出方式已确定，然后按目标 DPI 做文字专项审阅。该功能不会自动挪动图元；不需要检查所有文字时保持可选调用。

```python
import plotforge as pf

# d 为 Drawing、fig 为原生 Figure，也可以使用一张图的 PlotResult。
# 如果尚未通过 PlotForge save/preview 应用字体，先 pf.apply_fonts(d.figure)。
report = pf.review_text_layout(
    d, "review_text", dpi=300,
    overlap_ratio=.08, tolerance_pt=1,
    include_ticks=False, check_axes=False,
    # 仅明确知道为有意叠印的两段文字才进行排除；不能为了让报告为零而忽略问题。
    ignore_pairs=[("有意阴影", "有意前景")],
)
lookup = {entry["id"]: entry for entry in report["texts"]}
for issue in report["issues"]:
    print(issue["code"], issue["severity"], issue["bbox_px"], issue["suggestion"])
    for text_id in issue["text_ids"]:
        print(lookup[text_id])
print(report["marked_preview"])
# 实际打开标记预览，查看重叠位置。调整脚本完成后再次审阅。
# 正式保存后，pf.review_image() 查看原像素局部，pf.compare_images() 核对前后区别。
```

| 参数 | 默认 | 说明 |
|---|---|---|
| `source` | 必填 | 单个 Matplotlib Figure、Drawing、Layout 或单图 PlotResult；多图结果逐个传 `source.figures[i]`。 |
| `output_dir` | `None` | 只返回报告；给目录后保存 JSON、干净与标记 PNG（不同于正式导出）。 |
| `dpi` | 当前图 dpi | 按目标像素密度实际 Agg draw。不会保留诊断用 dpi 或替换原 canvas。绘图后端正常布局计算会执行。 |
| `include_ticks` | `False` | 检查刻度文字和轴偏移文字（默认检查标题、图例、轴标题、独立标注和表格文字）。 |
| `check_axes` | `False` | 额外检查所属轴之外的标注/表格文字。正常的轴标题、图例、刻度不按轴边界检查。 |
| `tight_export` | `False` | 固定画布超界为几何 error；明确将采用 bbox_inches='tight' 时只提示 warning。实际导出仍须查看。 |
| `ignore` | `()` | 与 check_quality 一样，明确的 Artist 或图元注册名称，可忽略意图明确的特定对象。 |
| `ignore_texts` | `()` | 匹配完整字符串并排除该文字；若同字符串多次出现，全部匹配。 |
| `ignore_pairs` | `()` | 两个精确字符串组成的无序对，只排除该对的交叠检查，不排除其他边界问题。 |
| `overlap_ratio` | `.08` | 交叠面积除以较小可见文字矩形面积；候选项需超过该比例。 |
| `min_overlap_area_px` | `4` | 交叠面积像素平方下限；实际计算使用当前 renderer。 |
| `tolerance_pt` | `1` | 物理 pt 容差（随 dpi 换算），忽略轻微边界接触。 |
| `preview_max_px` | `2200` | 标记/干净预览最长边，不改变报告原始像素坐标；细节检查以最终输出原像素为准。 |
| `max_issues` | `500` | 返回报告最多列出问题数，仍统计总数；截断时 `truncated=True`。 |
| `max_pixels` | `100000000` | 渲染像素安全上限，避免高 DPI 无必要耗费内存。 |
| `overwrite` | `False` | 只允许显式覆盖同名诊断输出，不接触正式图。 |

`text_layout.json` 中 `texts` 是每个检测到的文字（ID、文本、角色、轴编号、位置、渲染矩形、字号、旋转、对齐）；`issues` 含 ID、类型、严重度、相关文字 ID、交叠或超界区域、交叠面积/比例及建议；坐标统一为**左上原点像素**，不是数据坐标。`text_layout_preview.png` 是干净实际渲染缩略图，`text_layout_marked.png` 以棕黄框标候选警告、红框标几何错误。文字矩形的交叠并不证明实际墨迹被遮挡，旋转字和刻意重合均可能误报。也不能理解引线是否指向正确信息、图示化学原理是否真实、嵌入位图的文字是否清晰；`automatic_verdict=None` 始终表示未作这些判断。

在本页完整机制图示例中同步演练：

```bash
python plotforge/examples/recipes/interface_mechanism_review.py --out figures --text-review-dir figures_text_review --review-dir figures_image_review
```
