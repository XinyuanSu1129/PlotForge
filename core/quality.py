"""Opt-in geometric figure audit. Diagnostics only; no automatic repairs."""
from numbers import Real
from functools import wraps
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import PathCollection
from matplotlib.container import BarContainer
from matplotlib.figure import Figure as MPLFigure
from matplotlib.lines import Line2D
from matplotlib.legend import Legend
from matplotlib.patches import Patch
from matplotlib.text import Annotation, Text
from matplotlib.transforms import Bbox


_CODES = ("text_overlap", "text_clipped", "canvas_overflow", "small_font",
          "legend_obstructs_data", "legend_text_overflow", "artist_canvas_overflow")
_LIMITS = (
    "Text boxes and legend intersections are geometric estimates, not OCR or human aesthetic judgments.",
    "Intentional overlaps and annotations outside axes can be valid. Only actual clipping and significant intersections are flagged.",
    "Legend coverage checks 2D line paths, point centers and bar rectangles; it does not infer pixel-level occlusion, heatmap information, contour areas or 3D depth.",
    "Images and rendered 3D content can contain unreadable or overlapping embedded text; only separate vector text is inspected.",
    "Canvas bounds are evaluated at the live figure size; tightly cropped exports may expand beyond these bounds.",
    "This audit does not validate the scientific meaning, units, accuracy or suitability of plotted data.",
)


def _visible(artist):
    return artist.get_visible() and artist.get_alpha() != 0


def _box(b):
    if b is None:
        return None
    arr = np.asarray(b.extents, float)
    if not np.all(np.isfinite(arr)) or b.width <= 0 or b.height <= 0:
        return None
    return b


def _intersect(a, b):
    if a is None or b is None:
        return None
    return _box(Bbox.intersection(a, b))


def _area(b):
    return 0.0 if b is None else b.width * b.height


def _outside(box, boundary, tolerance):
    return (box.x0 < boundary.x0 - tolerance or box.y0 < boundary.y0 - tolerance
            or box.x1 > boundary.x1 + tolerance or box.y1 > boundary.y1 + tolerance)


def _rect(b, factor):
    # Coordinates are in physical pt, origin lower left of canvas.
    return [round(float(v * factor), 3) for v in b.extents]


def _bbox_text(t, renderer):
    # Annotation.get_window_extent() includes the arrow: inspect only the glyph box.
    if isinstance(t, Annotation):
        if hasattr(t, "_check_xy") and not t._check_xy(renderer):
            return None
        t.update_positions(renderer)
        return _box(Text.get_window_extent(t, renderer=renderer))
    return _box(t.get_window_extent(renderer=renderer))


def _axes_list(fig):
    """Include inset and nested children in stable parent order."""
    output = []
    seen = set()
    def visit(ax):
        if id(ax) in seen:
            return
        seen.add(id(ax))
        output.append(ax)
        for child in ax.child_axes:
            visit(child)
    for ax in fig.axes:
        visit(ax)
    return output


def _texts(fig):
    """Collect only actually visible, drawn tick labels; avoid axes-off hidden ticks."""
    seen = set()

    def emit(t, index, role, legend=None):
        if id(t) not in seen and _visible(t) and t.get_text().strip():
            seen.add(id(t))
            return (t, index, role, legend)
        return None

    for item in fig.texts:
        e = emit(item, None, "figure_text")
        if e:
            yield e
    for i, ax in enumerate(_axes_list(fig)):
        if not _visible(ax):
            continue
        for item in (ax.title, getattr(ax, "_left_title", None), getattr(ax, "_right_title", None)):
            if item is not None:
                e = emit(item, i, "title")
                if e:
                    yield e
        for item in ax.texts:
            e = emit(item, i, "annotation")
            if e:
                yield e
        if ax.axison:
            for axis in [ax.xaxis, ax.yaxis, getattr(ax, "zaxis", None)]:
                if axis is None or not _visible(axis):
                    continue
                for item, role in ((axis.label, "axis_label"), (axis.offsetText, "tick_offset")):
                    e = emit(item, i, role)
                    if e:
                        yield e
                low, high = sorted(axis.get_view_interval())
                tol = max(abs(high - low) * 1e-8, 1e-12)
                for tick in [*axis.get_major_ticks(), *axis.get_minor_ticks()]:
                    if not _visible(tick) or not low - tol <= tick.get_loc() <= high + tol:
                        continue
                    for item in (tick.label1, tick.label2):
                        e = emit(item, i, "tick_label")
                        if e:
                            yield e
    for legend, idx in _legends(fig):
        for item, role in [(t, "legend_label") for t in legend.get_texts()] + [(legend.get_title(), "legend_title")]:
            e = emit(item, idx, role, legend)
            if e:
                yield e


def _legends(fig):
    seen = set()
    found = [(leg, None) for leg in fig.legends]
    for i, ax in enumerate(_axes_list(fig)):
        # Additional legends may be attached with add_artist.
        found.extend((leg, i) for leg in ax.get_children() if isinstance(leg, Legend))
    for legend, idx in found:
        if legend is not None and id(legend) not in seen and _visible(legend):
            seen.add(id(legend))
            yield legend, idx


def _clipping_boundary(t):
    if not t.get_clip_on():
        return None
    boundary = _box(t.get_clip_box())
    # A clip path may be nonrectangular. Its bounding rectangle is an optimistic
    # test: outside this rectangle definitely clips, inside does not guarantee.
    try:
        p = t.get_clip_path()
        if p is not None:
            path, affine = p.get_transformed_path_and_affine()
            cb = _box(path.get_extents(affine))
            boundary = _intersect(boundary, cb) if boundary is not None else cb
    except (TypeError, AttributeError, ValueError):
        pass
    return boundary


def _line_hits(line, box):
    if not _visible(line):
        return False
    try:
        path = line.get_transform().transform_path(line.get_path())
        if (line.get_linestyle() not in ("None", "none", " ", "", None)
                and line.get_linewidth() > 0 and path.intersects_bbox(box, filled=False)):
            return True
        if line.get_marker() not in ("None", "none", " ", "", None) and line.get_markersize() > 0:
            xy = path.vertices
            return bool(np.any((xy[:, 0] >= box.x0) & (xy[:, 0] <= box.x1)
                               & (xy[:, 1] >= box.y0) & (xy[:, 1] <= box.y1)))
    except (ValueError, TypeError, AttributeError):
        pass
    return False


def _data_obstruction(fig, legend, bounds, renderer, tolerance, ignore):
    """Legend occlusion candidates; restrict to plotted 2D data, never background raster."""
    evidence = []
    for i, ax in enumerate(_axes_list(fig)):
        if (ax.name != "rectilinear" or not _visible(ax) or ax.get_label() == "<colorbar>"
                or hasattr(ax, "_colorbar")):
            continue
        # Free-form Drawing/Render axes are not scientific data axes.
        if not ax.axison:
            continue
        box = _intersect(bounds, _box(ax.bbox))
        if box is None or min(box.width, box.height) <= 2 * tolerance:
            continue
        box = box.padded(-tolerance)
        lines = 0
        for line in ax.lines:
            if id(line) in ignore or line.get_zorder() > legend.get_zorder():
                continue
            # Exclude axvline/axhline reference marks and non-data transforms.
            if line.get_transform() is not ax.transData:
                continue
            if _line_hits(line, box):
                lines += 1
        points = 0
        for coll in ax.collections:
            if (not isinstance(coll, PathCollection) or not _visible(coll) or id(coll) in ignore
                    or coll.get_zorder() > legend.get_zorder()):
                continue
            if coll.get_offset_transform() is not ax.transData:
                continue
            try:
                xy = np.ma.asarray(coll.get_offsets(), dtype=float).filled(np.nan)
                xy = coll.get_offset_transform().transform(xy)
                mask = ((xy[:, 0] >= box.x0) & (xy[:, 0] <= box.x1)
                        & (xy[:, 1] >= box.y0) & (xy[:, 1] <= box.y1))
                points += int(mask.sum())
            except (ValueError, TypeError, IndexError):
                continue
        bars = 0
        for container in ax.containers:
            if not isinstance(container, BarContainer):
                continue
            for patch in container.patches:
                if (id(patch) in ignore or not _visible(patch)
                        or patch.get_zorder() > legend.get_zorder()):
                    continue
                bb = _box(patch.get_window_extent(renderer))
                overlap = _intersect(bb, box)
                if bb is not None and _area(overlap) >= .15 * min(_area(bb), _area(box)):
                    bars += 1
        if lines or points or bars:
            evidence.append(dict(axes=i, lines=lines, points=points, bars=bars))
    return evidence


def _figure_list(source):
    if isinstance(source, MPLFigure):
        return [source]
    if hasattr(source, "figures"):
        return list(source.figures)
    if hasattr(source, "figure"):
        fig = source.figure
        return [] if fig is None else [fig]
    raise TypeError("check_quality 需要 PlotForge 绘图结果或 Matplotlib Figure（不支持单独的位图）")


def _font_audit(function):
    @wraps(function)
    def wrapper(source, **kwargs):
        from ..styles.fonts import font_context, apply_fonts
        figures = _figure_list(source)
        if isinstance(source, MPLFigure) and not hasattr(source, "_plotforge_family"):
            return function(source, **kwargs)
        with font_context(getattr(figures[-1], "_plotforge_family", None) if figures else None):
            for fig in figures:
                apply_fonts(fig)
            return function(source, **kwargs)
    return wrapper


@_font_audit
def check_quality(source, *, min_font_pt=8.0, overlap_ratio=.25, tolerance_pt=1.0,
                  check_legend=True, ignore=(), ignore_codes=(), max_issues=200,
                  prepare=True, tight_export=None):
    """Inspect visible figure geometry. Return a JSON-serializable report.

    No repair or scientific data changes. The normal PlotForge preview styling
    pass and a renderer draw may run to measure final artist locations.
    See docs/QUALITY.md for limits and examples.
    """
    for value, name, lower, upper in [
        (min_font_pt, "min_font_pt", 0, float("inf")),
        (overlap_ratio, "overlap_ratio", 0, 1),
        (tolerance_pt, "tolerance_pt", 0, float("inf")),
    ]:
        if not isinstance(value, Real) or not np.isfinite(value) or not lower <= value <= upper:
            raise ValueError(f"{name} 不在有效范围")
    if overlap_ratio == 0:
        raise ValueError("overlap_ratio 需要大于零")
    if not isinstance(max_issues, int) or max_issues < 1:
        raise ValueError("max_issues 需要正整数")
    if tight_export not in (True, False, None):
        raise ValueError("tight_export 仅接受 True/False/None")
    if isinstance(ignore_codes, str):
        ignore_codes = (ignore_codes,)
    if set(ignore_codes) - set(_CODES):
        raise ValueError(f"未知 ignore_codes，支持 {_CODES}")
    if isinstance(ignore, str) or hasattr(ignore, "get_visible"):
        ignore = (ignore,)
    names = getattr(source, "__dict__", {}).get("_elements", {})
    ignored_ids = set()
    for item in ignore:
        if isinstance(item, str):
            if item not in names:
                raise ValueError(f"未注册图元名称：{item}")
            item = names[item]
        if not hasattr(item, "get_visible"):
            raise TypeError("ignore 中应为已注册名称或 Matplotlib Artist")
        ignored_ids.add(id(item))
    if prepare and hasattr(source, "_prepare"):
        source._prepare()
    figures = _figure_list(source)
    issues, counts = [], {"error": 0, "warning": 0}
    checked = {"figures": len(figures), "axes": 0, "texts": 0, "legends": 0}
    for fi, fig in enumerate(figures):
        if not isinstance(fig, MPLFigure):
            raise TypeError("不支持非 Matplotlib 的 figure")
        original_canvas = fig.canvas
        try:
            canvas = FigureCanvasAgg(fig)
            canvas.draw()
            renderer = canvas.get_renderer()
            factor = 72.0 / fig.dpi
            tolerance = tolerance_pt / factor
            fb = fig.bbox
            export = getattr(source, "export", None) or getattr(getattr(source, "style", None), "export", None)
            tight = bool(getattr(export, "tight", hasattr(source, "figures"))) and not getattr(source, "_fixed_size", False)
            if tight_export is not None:
                tight = bool(tight_export)
            checked["axes"] += len(_axes_list(fig))

            def add(code, severity, bbox, idx, suggestion, **details):
                if code in ignore_codes:
                    return
                counts[severity] += 1
                if len(issues) < max_issues:
                    issues.append(dict(code=code, severity=severity, figure=fi, axes=idx,
                                       bbox_pt=_rect(bbox, factor), suggestion=suggestion, **details))

            records = []
            for t, idx, role, legend in _texts(fig):
                if id(t) in ignored_ids or (legend is not None and id(legend) in ignored_ids):
                    continue
                try:
                    bb = _bbox_text(t, renderer)
                except (ValueError, RuntimeError):
                    continue
                if bb is None:
                    continue
                checked["texts"] += 1
                label = t.get_text()[:200]
                details = dict(text=label, role=role)
                if t.get_fontsize() < min_font_pt:
                    add("small_font", "warning", bb, idx,
                        "Increase the font size or use a larger figure.",
                        message="Text is below the configured font threshold.",
                        font_pt=float(t.get_fontsize()), threshold_pt=float(min_font_pt), **details)
                # Distinguish real clipping from outside-axes annotations that are intentionally unclipped.
                clip = _clipping_boundary(t)
                if clip is not None and _outside(bb, clip, tolerance):
                    add("text_clipped", "error", bb, idx,
                        "Move the text inside its clipping boundary or disable clipping intentionally.",
                        message="Text extends beyond its clip boundary.", **details)
                if _outside(bb, fb, tolerance):
                    add("canvas_overflow", "warning" if tight else "error", bb, idx,
                        "Increase figure margins or reposition the text; use tight export if a flexible canvas is acceptable.",
                        message="Text extends beyond the current figure canvas.", **details)
                visible_box = _intersect(bb, fb)
                if clip is not None:
                    visible_box = _intersect(visible_box, clip)
                if visible_box is not None:
                    records.append((visible_box, idx, role, label, legend))

            # Sweep along x instead of checking all pairs on dense tick labels.
            records.sort(key=lambda x: x[0].x0)
            for i, (a, axa, ra, ta, la) in enumerate(records):
                for j in range(i + 1, len(records)):
                    b, axb, rb, tb, lb = records[j]
                    if b.x0 >= a.x1 - tolerance:
                        break
                    cr = _intersect(a, b)
                    if cr is None or min(cr.width, cr.height) <= tolerance:
                        continue
                    ratio = _area(cr) / min(_area(a), _area(b))
                    if ratio >= overlap_ratio:
                        add("text_overlap", "warning", cr, axa,
                            "Adjust label position, alignment, rotation, margins or font size; ignore intentional overlaps.",
                            message="Visible text bounding boxes significantly intersect.",
                            text=ta, role=ra, other_text=tb, other_role=rb, other_axes=axb,
                            overlap_ratio=round(float(ratio), 3),
                            other_bbox_pt=_rect(b, factor), first_bbox_pt=_rect(a, factor))

            # Unclipped vector marks extending beyond the canvas are distinct from
            # data curves intentionally clipped by the axes.
            for idx, ax in enumerate(_axes_list(fig)):
                if not _visible(ax):
                    continue
                for a in [*ax.patches, *ax.lines]:
                    if (id(a) in ignored_ids or not _visible(a) or a.get_clip_on()
                            or not isinstance(a, (Line2D, Patch))):
                        continue
                    try:
                        bb = a.get_window_extent(renderer)
                        # Horizontal/vertical lines can have a zero width/height
                        # bounding box. Include stroke thickness so they are checked.
                        pad = max(0.01, float(a.get_linewidth()) / 2 / factor)
                        bb = _box(bb.padded(pad))
                    except (ValueError, TypeError, RuntimeError):
                        continue
                    if bb is not None and _outside(bb, fb, tolerance):
                        add("artist_canvas_overflow", "warning" if tight else "error", bb, idx,
                            "Reposition or resize the free-form mark, or enlarge the figure canvas.",
                            message="An unclipped vector mark extends beyond the canvas.",
                            artist=type(a).__name__)

            if check_legend:
                for legend, idx in _legends(fig):
                    if id(legend) in ignored_ids:
                        continue
                    bb = _box(legend.get_window_extent(renderer))
                    if bb is None:
                        continue
                    checked["legends"] += 1
                    if _outside(bb, fb, tolerance):
                        add("canvas_overflow", "warning" if tight else "error", bb, idx,
                            "Reposition the legend or reserve space for it within the figure.",
                            message="Legend frame extends beyond the current figure canvas.",
                            role="legend")
                    for t in [*legend.get_texts(), legend.get_title()]:
                        if not _visible(t) or not t.get_text().strip() or id(t) in ignored_ids:
                            continue
                        tb = _bbox_text(t, renderer)
                        if tb is not None and _outside(tb, bb, tolerance):
                            add("legend_text_overflow", "warning", tb, idx,
                                "Increase legend spacing or reduce font size and review the legend frame.",
                                message="Legend text extends beyond its legend frame.",
                                text=t.get_text()[:200], role="legend_label")
                    evidence = _data_obstruction(fig, legend, bb, renderer, tolerance, ignored_ids)
                    if evidence:
                        add("legend_obstructs_data", "warning", bb, idx,
                            "Move the legend outside the data area or choose a less obstructive location.",
                            message="Legend overlaps plotted 2D data geometry; visually confirm coverage.",
                            evidence=evidence)
        finally:
            fig.set_canvas(original_canvas)
    total = sum(counts.values())
    return dict(ok=None if not figures else total == 0,
                status="not_applicable" if not figures else "issues_found" if total else "pass",
                checked=checked, counts=counts, issues=issues,
                truncated=max(0, total-len(issues)), bbox_unit="pt",
                bbox_origin="figure_lower_left", bbox_order=["x0","y0","x1","y1"],
                limitations=list(_LIMITS))
