"""Inspect the *rendered* pixels of a scientific figure without changing the source.

The review artifacts are deliberately not an automated aesthetic/scientific verdict.
Use the overview first, examine the numbered source-pixel crops, then edit the
drawing script and compare the next export.
"""

from pathlib import Path
from collections.abc import Mapping, Sequence
import hashlib
import json
import math
import warnings

from PIL import Image, ImageDraw, ImageFont, ImageOps

_LIMITATIONS = (
    "仅整理最终位图供人或多模态模型视觉复核；不识别科研事实、化学守恒、图像美观或实验可靠性。",
    "overview/contact_sheet 会按比例缩小供整体浏览；region_NN.png 是源像素裁片，不作插值放大。",
    "默认网格采样只查看代表局部，不保证全图每一像素均经过审查；高密度区域应另传 regions。",
    "坐标原点在原图（EXIF 转正后）左上，x 向右、y 向下；边界为半开区间。",
)


def _positive_int(value, name, *, lower=1, upper=None):
    if isinstance(value, bool) or not isinstance(value, int) or not (lower <= value):
        raise ValueError(f"{name} 需为整数且不小于 {lower}")
    if upper is not None and value > upper:
        raise ValueError(f"{name} 不得大于 {upper}")
    return value


def _read(source, max_pixels):
    path = Path(source)
    # Keep Pillow's decompression-bomb guard enabled. The explicit limit allows
    # review of normal large academic figures (up to the configured safe bound).
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", Image.DecompressionBombWarning)
        with Image.open(path) as opened:
            w, h = opened.size
            if w * h > max_pixels:
                raise ValueError(f"source 含 {w*h:,} 像素，超出 max_pixels={max_pixels:,}；先导出较小预览")
            if getattr(opened, "n_frames", 1) != 1:
                raise ValueError("source 应为单张静态图像，非多帧文件")
            image = ImageOps.exif_transpose(opened)
            # Crops retain source color mode when PNG supports it. Native
            # 16-bit grayscale is preserved; CMYK/other unsupported modes
            # are explicitly converted and recorded.
            source_mode = image.mode
            if image.mode == "F":
                raise ValueError("source 是浮点原始像素，请先导出显示用 RGB/灰度 PNG，不应将原始数据隐式量化")
            if image.mode == "I":
                lo, hi = image.getextrema()
                if lo < 0 or hi > 65535:
                    raise ValueError("source 是超出 16-bit PNG 范围的整数数据，请先独立导出显示图")
                image = image.convert("I;16")
            if image.mode not in ("1", "L", "LA", "P", "RGB", "RGBA", "I", "I;16", "I;16B"):
                image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
            elif image.mode == "P":
                image = image.convert("RGBA" if "transparency" in image.info else "RGB")
            elif image.mode == "I;16B":
                image = image.convert("I;16")
            else:
                image.load()
    return path, image, source_mode


def _thumbnail(image, max_edge, fill="#ffffff"):
    result = image.copy()
    result.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
    result = result.convert("RGBA")
    board = Image.new("RGB", result.size, fill)
    board.paste(result, mask=result.getchannel("A"))
    return board


def _ranges(size, regions, units, grid, crop_size):
    w, h = size
    if units not in ("fraction", "pixel"):
        raise ValueError("units 应为 'fraction'（0–1）或 'pixel'")
    if regions is None:
        if not isinstance(grid, Sequence) or len(grid) != 2:
            raise ValueError("grid 应为 (列数, 行数)")
        cols, rows = (
            _positive_int(grid[0], "grid[0]", upper=12),
            _positive_int(grid[1], "grid[1]", upper=12),
        )
        if cols * rows > 36:
            raise ValueError("grid 最多 36 个局部；可使用 regions 明确选区")
        cw, ch = min(w, crop_size), min(h, crop_size)
        # Evenly distribute crop centers from near an edge to the opposite edge.
        # Small source images can otherwise produce duplicate crops.
        xstarts = sorted({round(i * (w - cw) / max(cols - 1, 1)) for i in range(cols)}) if cols > 1 else [(w-cw)//2]
        ystarts = sorted({round(i * (h - ch) / max(rows - 1, 1)) for i in range(rows)}) if rows > 1 else [(h-ch)//2]
        return [(f"grid_{j+1}_{i+1}", (x, y, x+cw, y+ch))
                for j, y in enumerate(ystarts) for i, x in enumerate(xstarts)]

    if not isinstance(regions, Mapping) or not 1 <= len(regions) <= 36:
        raise ValueError("regions 应为 1–36 项的映射：{'区域名': (x0,y0,x1,y1)}")
    result = []
    for name, value in regions.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("regions 名称需为非空字符串")
        if not isinstance(value, Sequence) or len(value) != 4:
            raise ValueError(f"regions[{name!r}] 需为四个边界数值")
        try:
            a, b, c, d = (float(v) for v in value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"regions[{name!r}] 边界应为有限数值") from exc
        limx, limy = (1, 1) if units == "fraction" else size
        if not all(math.isfinite(v) for v in (a,b,c,d)) or not (0 <= a < c <= limx and 0 <= b < d <= limy):
            raise ValueError(f"regions[{name!r}] 需满足 0≤x0<x1≤{limx}, 0≤y0<y1≤{limy}")
        sx, sy = size if units == "fraction" else (1, 1)
        # Enclose the fractional region exactly; never resample source crop.
        rect = (math.floor(a*sx), math.floor(b*sy), math.ceil(c*sx), math.ceil(d*sy))
        result.append((name, rect))
    return result


def _font(size):
    # The diagnostic sheet uses ASCII IDs/coordinates only (user region names
    # are preserved in JSON). Avoid platform-dependent CJK fallback.
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow 10.0 lacks the size keyword.
        return ImageFont.load_default()


def _fit_font(draw, text, width, size=18):
    while size > 8 and draw.textlength(text, font=_font(size)) > width:
        size -= 1
    return _font(size)


def _digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for data in iter(lambda: stream.read(1024*1024), b""):
            h.update(data)
    return h.hexdigest()


def _check_output(outdir, names, overwrite):
    if outdir.is_file():
        raise ValueError(f"output_dir={outdir} 是文件")
    conflicts = [str(outdir / name) for name in names if (outdir / name).exists()]
    if conflicts and not overwrite:
        raise FileExistsError(f"审阅输出已存在：{conflicts[0]}；请换目录或设 overwrite=True")


def review_image(source, output_dir, *, regions=None, units="fraction", grid=(3, 2),
                 crop_size=960, overview_max_px=1600, sheet_tile_px=440,
                 max_pixels=160_000_000, overwrite=False):
    """Export a rendered image review package and return a JSON-ready mapping.

    source must be a static raster file. regions maps names to (x0,y0,x1,y1),
    in normalized top-left fractions by default or explicit source pixels.
    Unscaled lossless PNG crops, downscaled overview, labelled location map,
    and a contact sheet are written below output_dir. Nothing overwrites the
    source, and previous review packages are preserved unless requested.
    """
    crop_size = _positive_int(crop_size, "crop_size", upper=4096)
    overview_max_px = _positive_int(overview_max_px, "overview_max_px", lower=128, upper=4096)
    sheet_tile_px = _positive_int(sheet_tile_px, "sheet_tile_px", lower=128, upper=1200)
    max_pixels = _positive_int(max_pixels, "max_pixels", upper=180_000_000)
    path, image, source_mode = _read(source, max_pixels)
    out = Path(output_dir)
    ranges = _ranges(image.size, regions, units, grid, crop_size)
    identifiers = [f"R{i:02d}" for i in range(1, len(ranges)+1)]
    names = ["overview.png", "locations.png", "contact_sheet.png", "review.json"] + [
        f"region_{i:02d}.png" for i in range(1,len(ranges)+1)
    ]
    if any((out / name).resolve() == path.resolve() for name in names):
        raise ValueError("output_dir 中的审阅输出会覆盖 source，请选择另一目录")
    _check_output(out, names, overwrite)
    out.mkdir(parents=True, exist_ok=True)

    w, h = image.size
    overview = _thumbnail(image, overview_max_px)
    overview.save(out / "overview.png")
    locations = overview.copy()
    pen = ImageDraw.Draw(locations)
    scale_x, scale_y = overview.width / w, overview.height / h
    records = []
    thumbs = []
    colors = ("#245975", "#bc573b", "#337b61", "#765c99")
    width = max(2, overview.width // 480)
    label_font = _font(max(14, min(24, overview.width // 72)))
    for index, ((name, (x0,y0,x1,y1)), identifier) in enumerate(zip(ranges, identifiers),1):
        target = out / f"region_{index:02d}.png"
        crop = image.crop((x0,y0,x1,y1))
        crop.save(target, format="PNG")
        thumbs.append(_thumbnail(crop, sheet_tile_px))
        color = colors[(index-1) % len(colors)]
        ox0,oy0,ox1,oy1 = x0*scale_x,y0*scale_y,x1*scale_x,y1*scale_y
        pen.rectangle((ox0,oy0,min(overview.width-1,ox1),min(overview.height-1,oy1)),
                      outline=color,width=width)
        label_w = pen.textlength(identifier,font=label_font) + 10
        label_h = label_font.getbbox("Ag")[3] + 8
        lx = min(overview.width-label_w,max(0,ox0+width))
        ly = min(overview.height-label_h,max(0,oy0+width))
        pen.rectangle((lx,ly,lx+label_w,ly+label_h),fill=color)
        pen.text((lx+5,ly+2),identifier,fill="white",font=label_font)
        records.append({
            "id":identifier, "name":name, "bbox_px":[x0,y0,x1,y1],
            "bbox_fraction":[x0/w,y0/h,x1/w,y1/h],
            "size_px":[crop.width,crop.height],
            "path":str(target.resolve()), "contact_preview_px":list(thumbs[-1].size),
            "resampled":False,
        })
    locations.save(out / "locations.png")

    ncol = min(3, len(records))
    margin, gap, caption = 22, 14, 55
    cell_w = sheet_tile_px + 2*gap
    cell_h = sheet_tile_px + 2*gap + caption
    nrow = math.ceil(len(records) / ncol)
    sheet_width = margin*2+ncol*cell_w
    board_overview = _thumbnail(locations, sheet_width-2*margin)
    sheet_h = margin*2 + 48 + board_overview.height + gap + nrow*cell_h
    if sheet_width * sheet_h > 45_000_000:
        raise ValueError("审阅拼版超过 4500 万像素；请减少选区数或 sheet_tile_px")
    sheet = Image.new("RGB",(sheet_width,sheet_h),"#f4f7f7")
    painter = ImageDraw.Draw(sheet)
    title = f"Source {w:,} x {h:,} px  |  Review map + source-pixel crops"
    painter.text((margin,margin),title,font=_fit_font(painter,title,sheet_width-2*margin),fill="#233941")
    sheet.paste(board_overview,((sheet_width-board_overview.width)//2,margin+36))
    top = margin+36+board_overview.height+gap
    for i,(record,thumb) in enumerate(zip(records,thumbs)):
        r,c = divmod(i,ncol)
        x=margin+c*cell_w; y=top+r*cell_h
        painter.rounded_rectangle((x+2,y+2,x+cell_w-2,y+cell_h-2),radius=9,fill="#ffffff",outline="#d6e2e4")
        x0,y0,x1,y1=record["bbox_px"]
        painter.text((x+gap,y+8),f'{record["id"]}  |  {record["size_px"][0]} x {record["size_px"][1]} px',
                     font=_font(16),fill="#233941")
        painter.text((x+gap,y+28),f"({x0},{y0}) - ({x1},{y1})",font=_font(13),fill="#5a747c")
        sheet.paste(thumb,(x+(cell_w-thumb.width)//2,y+caption+(sheet_tile_px-thumb.height)//2))
    sheet.save(out/"contact_sheet.png")

    report={
        "source":{"path":str(path.resolve()),"sha256":_digest(path),"size_px":[w,h],
                  "source_mode":source_mode,"crop_mode":image.mode},
        "coordinate_system":"display-oriented source pixels; upper-left origin; half-open bounds",
        "overview":{"path":str((out/"overview.png").resolve()),"size_px":list(overview.size)},
        "locations":str((out/"locations.png").resolve()),
        "contact_sheet":str((out/"contact_sheet.png").resolve()),
        "regions":records,"automatic_verdict":None,"limitations":list(_LIMITATIONS),
    }
    (out/"review.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return report


def compare_images(before, after, output_dir, *, regions=None, grid=(3,2),
                   crop_size=960, overview_max_px=1200, sheet_tile_px=440,
                   max_pixels=160_000_000, overwrite=False):
    """Compare two renders at corresponding normalized image coordinates.

    The same fractional regions are reviewed on both images (possibly different
    resolutions/aspects); this is not image registration and does not score
    which figure is better. Review crops remain unscaled PNG files.
    """
    out=Path(output_dir)
    _check_output(out,["comparison.png","comparison.json"],overwrite)
    options=dict(units="fraction",grid=grid,crop_size=crop_size,
                 overview_max_px=overview_max_px,sheet_tile_px=sheet_tile_px,
                 max_pixels=max_pixels,overwrite=overwrite)
    first=review_image(before,out/"before",regions=regions,**options)
    # Ensure identical fractional locations, even when resolutions differ.
    same={item["name"]:item["bbox_fraction"] for item in first["regions"]}
    second=review_image(after,out/"after",regions=same,**options)
    overview_edge=max(overview_max_px,sheet_tile_px)
    dim=2*(overview_edge+24)+24
    pair=[]
    for report in (first,second):
        with Image.open(report["overview"]["path"]) as f:
            pair.append(_thumbnail(f,overview_edge))
    overview_h=max(x.height for x in pair)
    row_h=sheet_tile_px+80
    height=overview_h+90+len(first["regions"])*row_h
    if dim*height>45_000_000:
        raise ValueError("对比拼版超过 4500 万像素；请减少选区数或缩小 overview_max_px、sheet_tile_px")
    card=Image.new("RGB",(dim,height),"#f4f7f7")
    draw=ImageDraw.Draw(card)
    for i,(im,label,report) in enumerate(zip(pair,("BEFORE","AFTER"),(first,second))):
        x=24+i*(overview_edge+24)
        draw.text((x,16),f'{label}  {report["source"]["size_px"][0]} x {report["source"]["size_px"][1]} px',
                  font=_font(20),fill="#233941")
        card.paste(im,(x+(overview_edge-im.width)//2,49))
    for k,(a,b) in enumerate(zip(first["regions"],second["regions"])):
        y=overview_h+68+k*row_h
        for i,rec in enumerate((a,b)):
            x=24+i*(overview_edge+24)
            draw.text((x,y),f'{rec["id"]}  |  {rec["size_px"][0]} x {rec["size_px"][1]} source px',
                      font=_font(16),fill="#233941")
            with Image.open(rec["path"]) as f:
                im=_thumbnail(f,sheet_tile_px)
            card.paste(im,(x+(overview_edge-im.width)//2,y+27))
    card.save(out/"comparison.png")
    report={
        "before":first,"after":second,"comparison":str((out/"comparison.png").resolve()),
        "automatic_verdict":None,"limitations":list(_LIMITATIONS)+["对应归一化坐标非图像配准；不同版面时应另选对应内容。"],
    }
    (out/"comparison.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return report


__all__=["review_image","compare_images"]
