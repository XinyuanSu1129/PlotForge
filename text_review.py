"""Opt-in review of rendered text envelopes, with a separate diagnostic preview."""
from pathlib import Path
from numbers import Real
import json
import math

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.transforms import Bbox
from PIL import Image, ImageDraw

from .core.quality import (_figure_list, _axes_list, _texts, _bbox_text, _intersect,
                           _area, _outside, _clipping_boundary, _visible)
from .review import _check_output, _font, _positive_int

_LIMITATIONS = (
    "文字外接矩形交叠是候选警告，不等同于字形真实遮挡；旋转字、空白、刻意叠印可能误报。",
    "固定画布边界及显式裁剪边界越界是几何问题；bbox_inches='tight' 可能扩展导出边界。",
    "仅检查可收集的 Matplotlib 文字图元，不识别嵌入图片、三维渲染、Tex/特殊字形的实际墨迹、引线或语义。",
    "预览为指定 dpi 实际 Agg 渲染，可能触发 Matplotlib 正常布局计算；诊断框绘在独立位图，不自动改文字、位置、数据或导出文件。",
    "必须实际查看标记预览和最终导出图的原像素裁片；此报告不能证明图像美观或科学正确。",
)


def _number(value, name, minimum=0, maximum=float("inf")):
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f"{name} 应为 {minimum}–{maximum} 范围的有限数值")
    return float(value)


def _pixel_bbox(box, height):
    return [round(float(v), 3) for v in (box.x0,height-box.y1,box.x1,height-box.y0)]


def _collect(fig, axes):
    seen=set()
    for item,index,role,legend in _texts(fig):
        if index is not None and not _visible(axes[index]):
            continue
        seen.add(id(item))
        yield item,index,role,legend
    # Table labels are held by Cells, rather than by ax.texts.
    for index, ax in enumerate(axes):
        if not _visible(ax):
            continue
        for table in ax.tables:
            if not _visible(table):
                continue
            for cell in table.get_celld().values():
                item=cell.get_text()
                if id(item) not in seen and _visible(cell) and _visible(item) and item.get_text().strip():
                    seen.add(id(item))
                    yield item,index,"table_label",table


def _diagnostic_image(canvas, height, records, issues, max_edge):
    clean=Image.frombuffer("RGBA",canvas.get_width_height(),canvas.buffer_rgba()).copy()
    clean.thumbnail((max_edge,max_edge),Image.Resampling.LANCZOS)
    paper=Image.new("RGB",clean.size,"white")
    paper.paste(clean,mask=clean.getchannel("A"))
    marked=paper.copy()
    painter=ImageDraw.Draw(marked)
    sx,sy=marked.width/canvas.get_width_height()[0],marked.height/height
    status={}
    for issue in issues:
        for ident in issue["text_ids"]:
            if status.get(ident)!="error":
                status[ident]=issue["severity"]
    stroke=max(2,round(marked.width/800)); label_font=_font(max(12,min(21,marked.width//80)))
    labels=[]
    for record in records:
        ident=record["id"]
        if ident not in status:
            continue
        colour="#b92e3a" if status[ident]=="error" else "#af771c"
        a,b,c,d=record["bbox_px"]
        x0,x1=[min(marked.width-1,max(0,v*sx)) for v in (a,c)]
        y0,y1=[min(marked.height-1,max(0,v*sy)) for v in (b,d)]
        painter.rectangle((x0,y0,x1,y1),outline=colour,width=stroke)
        labels.append((ident,colour,x0,y0,x1,y1))
    occupied=[]
    for ident,colour,x0,y0,x1,y1 in labels:
        tw=painter.textlength(ident,font=label_font)+8
        th=label_font.getbbox("Ag")[3]+6
        # Place diagnostic IDs in nearby free label slots when possible. The
        # ID chips themselves are not part of the original text audit.
        choices=[(x0,y0-th),(x1-tw,y0-th),(x0,y1),(x1-tw,y1),
                 (x0-tw,y0),(x1,y0),(x0,y0-2*th),(x0,y1+th)]
        for i,(cx,cy) in enumerate(choices):
            lx=min(max(0,marked.width-tw),max(0,cx))
            ly=min(max(0,marked.height-th),max(0,cy))
            chip=(lx,ly,lx+tw,ly+th)
            if not any(chip[0]<b[2] and b[0]<chip[2] and chip[1]<b[3] and b[1]<chip[3] for b in occupied):
                break
        occupied.append(chip)
        # Leader only when a chip has to be displaced beyond the source box.
        if i>=4:
            painter.line((lx+tw/2,ly+th/2,(x0+x1)/2,(y0+y1)/2),fill=colour,width=stroke)
        painter.rectangle(chip,fill=colour)
        painter.text((lx+4,ly+1),ident,font=label_font,fill="white")
    return paper, marked


def review_text_layout(source, output_dir=None, *, dpi=None, include_ticks=False,
                       check_axes=False, tight_export=False, ignore=(), ignore_texts=(),
                       ignore_pairs=(), overlap_ratio=.08, min_overlap_area_px=4,
                       tolerance_pt=1.0, preview_max_px=2200, max_issues=500,
                       max_pixels=100_000_000, overwrite=False):
    """Review text layout at real canvas-draw positions, optionally writing PNG/JSON.

    source is one Matplotlib Figure or one-figure PlotForge Drawing/PlotResult.
    Rectangles use top-left display-pixel coordinates; overlap ratio compares to
    the smaller visible text rectangle. Ignore ticks by default; ignore accepts
    actual text artists or registered Drawing names. ignore_texts matches exact
    strings; ignore_pairs matches exact unordered pairs. check_axes checks only
    annotations/table labels, not normally outside axis titles and tick labels.
    No automatic modifications. See docs/MECHANISM_REVIEW.md for limitations.
    """
    overlap_ratio=_number(overlap_ratio,"overlap_ratio",1e-12,1)
    min_overlap_area_px=_number(min_overlap_area_px,"min_overlap_area_px")
    tolerance_pt=_number(tolerance_pt,"tolerance_pt")
    preview_max_px=_positive_int(preview_max_px,"preview_max_px",lower=128,upper=4096)
    max_issues=_positive_int(max_issues,"max_issues",upper=50_000)
    max_pixels=_positive_int(max_pixels,"max_pixels",upper=180_000_000)
    if any(not isinstance(v,bool) for v in (include_ticks,check_axes,tight_export,overwrite)):
        raise TypeError("include_ticks、check_axes、tight_export、overwrite 应为 bool")
    if dpi is not None:
        dpi=_number(dpi,"dpi",1,2400)
    try:
        figures=_figure_list(source)
    except TypeError as exc:
        raise TypeError("review_text_layout 的 source 需为 Matplotlib Figure 或 PlotForge 单图对象；位图请使用 review_image") from exc
    if len(figures)!=1 or not isinstance(figures[0],Figure):
        raise ValueError("source 应包含一个 Matplotlib Figure；多图结果请分别传入 source.figures[i]")
    fig=figures[0]
    if isinstance(ignore,str) or hasattr(ignore,"get_visible"):
        ignore=(ignore,)
    names=getattr(source,"__dict__",{}).get("_elements",{})
    ignored_ids=set()
    for item in ignore:
        if isinstance(item,str):
            if item not in names:
                raise ValueError(f"ignore 中未注册图元名称：{item}")
            item=names[item]
        if not hasattr(item,"get_visible"):
            raise TypeError("ignore 应为已注册图元名称或 Artist")
        ignored_ids.add(id(item))
    if isinstance(ignore_texts,str):
        ignore_texts=(ignore_texts,)
    try:
        ignore_texts=tuple(ignore_texts)
    except TypeError as exc:
        raise TypeError("ignore_texts 应为精确字符串列表") from exc
    if not all(isinstance(item,str) for item in ignore_texts):
        raise TypeError("ignore_texts 应为精确字符串列表")
    ignored_texts=set(ignore_texts)
    ignored_pairs=set()
    for pair in ignore_pairs:
        if isinstance(pair,str):
            raise ValueError("ignore_pairs 每项必须为两个精确文字字符串")
        try:
            pair=tuple(pair)
        except TypeError as exc:
            raise ValueError("ignore_pairs 每项必须为两个精确文字字符串") from exc
        if len(pair)!=2 or not all(isinstance(t,str) for t in pair):
            raise ValueError("ignore_pairs 每项必须为两个精确文字字符串")
        ignored_pairs.add(frozenset(pair))

    out=Path(output_dir) if output_dir is not None else None
    if out is not None:
        _check_output(out,["text_layout.json","text_layout_preview.png","text_layout_marked.png"],overwrite)
    effective_dpi=float(fig.dpi if dpi is None else dpi)
    w,h=[math.ceil(float(s)*effective_dpi) for s in fig.get_size_inches()]
    if w*h>max_pixels:
        raise ValueError(f"dpi 对应 {w*h:,} 像素，超过 max_pixels={max_pixels:,}；请选择较低 dpi")
    original_canvas,original_dpi=fig.canvas,fig.dpi
    records=[]; issues=[]; boxes=[]; skipped=[]; counts={"warning":0,"error":0}
    try:
        if fig.dpi!=effective_dpi:
            fig.set_dpi(effective_dpi)
        canvas=FigureCanvasAgg(fig)
        canvas.draw()
        renderer=canvas.get_renderer()
        width,height=canvas.get_width_height()
        fb=Bbox.from_bounds(0,0,width,height)
        axes=_axes_list(fig)
        tolerance=tolerance_pt*effective_dpi/72

        def issue(code,severity,ids,bbox,suggestion,**extra):
            counts[severity]+=1
            if len(issues)>=max_issues:
                return
            issues.append(dict(id=f"L{len(issues)+1:03d}",code=code,severity=severity,
                         text_ids=ids,bbox_px=_pixel_bbox(bbox,height),suggestion=suggestion,
                         geometry_only=True,**extra))

        for artist,index,role,owner in _collect(fig,axes):
            if id(artist) in ignored_ids or id(owner) in ignored_ids or artist.get_text() in ignored_texts:
                continue
            if not include_ticks and role in ("tick_label","tick_offset"):
                continue
            try:
                # Wrap at the same width as Text.draw when requested. Only the
                # temporary rendered string differs; the original text is restored.
                if artist.get_wrap():
                    with artist._cm_set(text=artist._get_wrapped_text()):
                        bb=_bbox_text(artist,renderer)
                else:
                    bb=_bbox_text(artist,renderer)
            except (ValueError,RuntimeError,TypeError) as exc:
                skipped.append(dict(text=artist.get_text(),reason=type(exc).__name__))
                continue
            if bb is None:
                continue
            try:
                anchor=artist.get_transform().transform(artist.get_unitless_position())
                anchor_px=[round(float(anchor[0]),3),round(height-float(anchor[1]),3)] if all(math.isfinite(v) for v in anchor) else None
            except (ValueError,TypeError,RuntimeError):
                anchor_px=None
            ident=f"T{len(records)+1:03d}"
            record=dict(id=ident,text=artist.get_text(),role=role,axes=index,
                        bbox_px=_pixel_bbox(bb,height),
                        anchor_px=anchor_px,
                        font_pt=float(artist.get_fontsize()),rotation=float(artist.get_rotation()),
                        ha=artist.get_ha(),va=artist.get_va())
            records.append(record)
            clip=_clipping_boundary(artist)
            if _outside(bb,fb,tolerance):
                severity="warning" if tight_export else "error"
                issue("figure_overflow",severity,[ident],bb,"检查固定画布裁切；挪动文字、扩大边距/画布；紧裁导出需单独复核。",
                      text=record["text"],boundary_px=_pixel_bbox(fb,height),
                      outside_area_px2=round(float(_area(bb)-_area(_intersect(bb,fb))),3))
            if clip is not None and _outside(bb,clip,tolerance):
                issue("clip_overflow","error",[ident],bb,"文字包络超出显式裁剪边界；检查是否被裁掉，或明确取消裁剪。",
                      text=record["text"],boundary_px=_pixel_bbox(clip,height))
            if check_axes and index is not None and role in ("annotation","table_label") and _outside(bb,axes[index].bbox,tolerance):
                issue("axes_overflow","warning",[ident],bb,"文字超出所属轴；轴外注释可能有意，检查是否需要挪回。",
                      text=record["text"],boundary_px=_pixel_bbox(axes[index].bbox,height))
            visible=_intersect(bb,fb)
            if clip is not None:
                visible=_intersect(visible,clip)
            if visible is not None:
                boxes.append((visible,record))
        boxes.sort(key=lambda item:item[0].x0)
        for i,(a,left) in enumerate(boxes):
            for j in range(i+1,len(boxes)):
                b,right=boxes[j]
                if b.x0>=a.x1-tolerance:
                    break
                if frozenset((left["text"],right["text"])) in ignored_pairs:
                    continue
                common=_intersect(a,b)
                if common is None or min(common.width,common.height)<=tolerance:
                    continue
                area=_area(common); ratio=area/min(_area(a),_area(b))
                if area>=min_overlap_area_px and ratio>=overlap_ratio:
                    issue("text_overlap","warning",[left["id"],right["id"]],common,
                          "候选交叠：查看局部图，调整文字锚点、对齐、行距、引线或预留空间；刻意重叠可排除。",
                          texts=[left["text"],right["text"]],overlap_area_px2=round(float(area),3),
                          overlap_ratio=round(float(ratio),5),
                          overlap_axes=[left["axes"],right["axes"]],
                          text_bboxes_px=[left["bbox_px"],right["bbox_px"]])
        report=dict(source_size_px=[width,height],dpi=effective_dpi,coordinate_system="top-left display pixels",
                    texts=records,issues=issues,counts=counts,checked_text_count=len(records),
                    skipped_texts=skipped,truncated=(sum(counts.values())>len(issues)),
                    automatic_verdict=None,limitations=list(_LIMITATIONS),preview=None,marked_preview=None)
        if out is not None:
            out.mkdir(parents=True,exist_ok=True)
            clean,marked=_diagnostic_image(canvas,height,records,issues,preview_max_px)
            clean.save(out/"text_layout_preview.png")
            marked.save(out/"text_layout_marked.png")
            report.update(preview=str((out/"text_layout_preview.png").resolve()),
                          marked_preview=str((out/"text_layout_marked.png").resolve()),
                          report=str((out/"text_layout.json").resolve()))
            (out/"text_layout.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
        return report
    finally:
        if fig.dpi!=original_dpi:
            fig.set_dpi(original_dpi)
        fig.set_canvas(original_canvas)
