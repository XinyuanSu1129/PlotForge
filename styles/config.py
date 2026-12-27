"""绘图参数按用途分组。长度用 pt，画布尺寸用英寸，颜色接受十六进制或 Matplotlib 色名。"""

from dataclasses import dataclass, field

import numpy as np
from matplotlib import colors, ticker
from .fonts import families, apply_fonts
from matplotlib.image import BboxImage

# 从下到上排列色标。Foreground and background use different hues.
GRADIENTS = {
    "sage": ("#dcece2", "#eef3e9", "#fafbf8"),
    "peach": ("#fffaeb", "#f7e0dd", "#ebdceb", "#dbdce0"),
    "mist": ("#e1ebf7", "#fafafa", "#fdf9ef", "#f7dfdf"),
    "wheat": ("#ebe9dc", "#faf8ed", "#faf0cb"),
    "clay": ("#fffaeb", "#f6e7dc", "#e4ede7", "#dce1e2"),
}


@dataclass(frozen=True)
class Canvas:
    size: tuple | None = None  # 宽、高；空值沿用各图比例
    face: str = "white"  # 图外底色
    gradient: str | tuple | None = "sage"  # 预设名、色标序列或 None
    angle: float = 90  # 0 向右，90 向上
    opacity: float = 1.0  # 渐变不透明度
    palette: tuple = (
        "#235587",
        "#b34940",
        "#597b63",
        "#855b81",
        "#ce8938",
        "#348b98",
        "#795943",
        "#52597c",
        "#99a14e",
        "#ad6585",
        "#64717c",
        "#328568",
        "#ae5935",
        "#51799d",
        "#754878",
        "#bc733f",
        "#598585",
        "#93856b",
        "#745463",
    )


@dataclass(frozen=True)
class Axis:
    label: str | None = None  # 坐标轴标题，空值沿用图型设置
    limits: tuple | None = None  # 上下限可分别留空
    scale: str | None = None  # linear、log、symlog、logit
    ticks: tuple | None = None  # 手动刻度位置
    labels: tuple | None = None  # 与 ticks 等长
    step: float | None = None  # 线性等距主刻度
    minor: int | None = None  # 每个主刻度区间细分份数
    decimals: int | None = None  # 小数位
    formatter: str | None = None  # 如 "{x:.1%}"
    rotation: float | None = None  # 刻度文字角度
    reverse: bool | None = None  # True 反向，False 正向
    labelpad: float = 6  # 标题与刻度距离


@dataclass(frozen=True)
class Frame:
    direction: str = "in"  # 主次刻度方向
    top: bool = True  # 顶边刻度
    right: bool = True  # 右边刻度
    length: float = 4.2  # 主刻度长度
    width: float = 0.85  # 主刻度宽度
    minor_length: float = 2.4
    minor_width: float = 0.65
    pad: float = 5  # 刻度数字间隔
    border: float = 0.95
    color: str = "#28282a"
    grid: bool | None = None  # None 自动跳过色块、饼图等
    grid_axis: str = "both"  # x、y、both
    grid_which: str = "major"
    grid_color: str = "#71767c"
    grid_alpha: float = 0.28
    grid_width: float = 0.6
    grid_style: str = "-"


def restore_backend_frame(ax, frame: Frame):
    """Restore a Cartesian frame intentionally removed by a plotting backend.

    Only call after a backend that despines a regular data axes (e.g. seaborn).
    Respect the selected frame and avoid changing special projections, hidden
    axes, broken-axis joins or caller-defined annotation axes.
    """
    if ax.name != "rectilinear" or not ax.axison:
        return
    for side, visible in (("left", True), ("bottom", True),
                          ("right", frame.right), ("top", frame.top)):
        ax.spines[side].set_visible(visible)


@dataclass(frozen=True)
class Type:
    title: float = 18
    label: float = 16
    tick: float = 13
    legend: float = 12
    note: float = 11
    weight: str = "bold"
    color: str = "#171719"
    title_pad: float = 9


@dataclass(frozen=True)
class Legend:
    visible: bool | None = None  # None 保留图型选择
    location: str | None = None
    anchor: tuple | None = None  # 坐标轴相对位置
    columns: int | None = None
    frame: bool = True
    face: str = "white"
    edge: str = "#565656"
    opacity: float = 0.82
    title: str | None = None
    spacing: float = 0.4
    handle: float = 1.8


@dataclass(frozen=True)
class Marks:
    # 参考线、区间与注释均使用原始数据单位，偏移用 pt。
    vertical: tuple = ()
    horizontal: tuple = ()
    xbands: tuple = ()  # ((左端, 右端), ...)
    ybands: tuple = ()
    notes: tuple = ()  # ((x, y, 文字), ...)
    offset: tuple = (5, 7)
    arrow: str | None = None
    color: str = "#964038"
    line: str = "--"
    width: float = 1.1
    shade: str = "#edc059"
    alpha: float = 0.23


@dataclass(frozen=True)
class Export:
    formats: tuple = ("png",)  # 可同时导出 png、pdf、svg、tiff 等
    dpi: int | None = None  # 统一指定时优先于方法 dpi
    tight: bool = True
    padding: float = 0.12
    transparent: bool = False
    name: str | None = None  # 自定义文件名主体，不含扩展名
    prefix: str = ""
    suffix: str = ""


@dataclass(frozen=True)
class Style:
    canvas: Canvas = field(default_factory=Canvas)
    x: Axis = field(default_factory=Axis)
    y: Axis = field(default_factory=Axis)
    z: Axis = field(default_factory=Axis)
    frame: Frame = field(default_factory=Frame)
    font: Type = field(default_factory=Type)
    legend: Legend = field(default_factory=Legend)
    marks: Marks = field(default_factory=Marks)
    export: Export = field(default_factory=Export)
    title: str | None = None  # 单图标题或整组图总标题
    annotations: tuple = ()  # 标注列表，在初次保存前统一绘制


def background(ax, c):
    # 在显示坐标中绘制，不修改数据范围、日期轴或对数轴。
    # Paint in display space so the gradient never contributes to autoscaling.
    if c.gradient is None or not c.opacity:
        return
    if isinstance(c.gradient, str) and c.gradient == "auto":
        from .themes import contrast_gradient

        lines = [line for line in ax.lines if line.get_visible()]
        color = lines[0].get_color() if lines else c.palette[0]
        if not lines and ax.collections and len(ax.collections[0].get_facecolors()):
            color = ax.collections[0].get_facecolors()[0]
        if not lines and ax.patches:
            color = ax.patches[0].get_facecolor()
        stops = contrast_gradient(color) if len(lines) < 2 else ("#eaf2f5", "#fffaf1")
    else:
        stops = GRADIENTS[c.gradient] if isinstance(c.gradient, str) else c.gradient
    y, x = np.mgrid[0:1:128j, 0:1:128j]
    theta = np.deg2rad(c.angle)
    ramp = x * np.cos(theta) + y * np.sin(theta)
    image = BboxImage(ax.bbox, origin="lower", interpolation="bilinear", zorder=-100, alpha=c.opacity)
    image.set_data(colors.LinearSegmentedColormap.from_list("paper", stops)((ramp - ramp.min()) / np.ptp(ramp)))
    image.set_gid("plotforge_background")
    image.set_clip_path(ax.patch)
    if ax.name == "3d":
        # 3D axes draw the frame first. 在 Figure 层放底色，避免覆盖三维坐标轴。
        ax.patch.set_alpha(0)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_pane_color((1, 1, 1, 0.12))
        ax.figure.add_artist(image)
    else:
        ax.add_artist(image)


def configure(axis, opt):
    """显式刻度优先，冲突时报告，不偷偷更改单位。"""
    a = axis.axes
    name = axis.axis_name
    if opt.scale:
        getattr(a, "set_" + name + "scale")(opt.scale)
    if opt.label is not None:
        axis.set_label_text(opt.label)
    axis.labelpad = opt.labelpad
    if opt.ticks is not None:
        if opt.step is not None:
            raise ValueError("ticks 与 step 不能同时指定")
        axis.set_ticks(opt.ticks, labels=opt.labels)
    elif opt.labels is not None:
        raise ValueError("labels 必须同时给出 ticks")
    if opt.step is not None:
        if axis.get_scale() != "linear":
            raise ValueError("step 仅用于线性轴")
        axis.set_major_locator(ticker.MultipleLocator(opt.step))
    if opt.minor and axis.get_scale() == "linear":
        axis.set_minor_locator(ticker.AutoMinorLocator(opt.minor))
    if opt.formatter:
        axis.set_major_formatter(ticker.StrMethodFormatter(opt.formatter))
    elif opt.decimals is not None:
        axis.set_major_formatter(ticker.FormatStrFormatter(f"%.{opt.decimals}f"))
    if opt.limits is not None:
        getattr(a, "set_" + name + "lim")(*opt.limits)
    if opt.reverse is not None:
        axis.set_inverted(opt.reverse)
    if opt.rotation is not None:
        axis.set_tick_params(labelrotation=opt.rotation)


def decorate(fig, s, family):
    # Save and display share one styling pass. 避免保存与预览重复添加注释。
    if getattr(fig, "_plotforge_ready", False):
        return
    fig._plotforge_ready = True
    c, f, t, m, l = s.canvas, s.frame, s.font, s.marks, s.legend
    if c.size:
        fig.set_size_inches(*c.size)
    fig.set_facecolor(c.face)
    axes = [ax for ax in fig.axes if not hasattr(ax, "_colorbar") and ax.get_label() != "<colorbar>"]
    if not axes:
        return
    main = max(axes, key=lambda a: a.get_position().width * a.get_position().height)
    if s.title:
        if getattr(fig, "_panels", False):
            fig.suptitle(s.title, fontsize=t.title, weight=t.weight)
        else:
            main.set_title(s.title, pad=t.title_pad)
    for a in fig.axes:
        data = a in axes
        flat = a.name == "rectilinear"
        if a.get_title() == "Untitled":
            a.set_title("")
        if a.get_title().startswith("Untitled: "):
            a.set_title(a.get_title()[10:])
        if data and not a.images and not getattr(a, "_overlay", False):
            background(a, c)
        if data and (a is main or getattr(fig, "_panels", False)):
            for dim in ("x", "y", "z"):
                if hasattr(a, dim + "axis"):
                    configure(getattr(a, dim + "axis"), getattr(s, dim))
            if flat:
                for v in m.vertical:
                    a.axvline(v, color=m.color, ls=m.line, lw=m.width)
                for v in m.horizontal:
                    a.axhline(v, color=m.color, ls=m.line, lw=m.width)
                for lo, hi in m.xbands:
                    a.axvspan(lo, hi, color=m.shade, alpha=m.alpha, zorder=0)
                for lo, hi in m.ybands:
                    a.axhspan(lo, hi, color=m.shade, alpha=m.alpha, zorder=0)
                for x, y, label in m.notes:
                    a.annotate(
                        label,
                        (x, y),
                        xytext=m.offset,
                        textcoords="offset points",
                        fontsize=t.note,
                        arrowprops=dict(arrowstyle=m.arrow, color=m.color) if m.arrow else None,
                    )
        if flat:
            sides = (
                dict(top=f.top and not getattr(a, "_broken_bottom", False), right=f.right)
                if data and not getattr(a, "_overlay", False)
                else {}
            )
            a.tick_params(which="major", direction=f.direction, length=f.length, width=f.width, pad=f.pad, **sides)
            a.tick_params(
                which="minor", direction=f.direction, length=f.minor_length, width=f.minor_width, **sides
            )
            for edge in a.spines.values():
                edge.set_linewidth(f.border)
                edge.set_color(f.color)
            a.set_axisbelow(True)
            grid = (
                f.grid
                if f.grid is not None
                else getattr(a, "_requested_grid", True)
                and not (
                    a.images
                    or getattr(a, "_no_grid", False)
                    or any(type(q).__name__ == "QuadMesh" for q in a.collections)
                )
            )
            a.grid(False, which="both")
            if data and grid and not getattr(a, "_overlay", False):
                a.grid(
                    True,
                    which=f.grid_which,
                    axis=f.grid_axis,
                    color=f.grid_color,
                    alpha=f.grid_alpha,
                    lw=f.grid_width,
                    ls=f.grid_style,
                )
        if data and flat and a is main and not getattr(fig, "_panels", False):
            if a.get_title():
                a.set_title(a.get_title(), pad=t.title_pad)
        a.title.set(size=t.title, weight=t.weight, color=t.color)
        for axis in (a.xaxis, a.yaxis, getattr(a, "zaxis", None)):
            if axis is None:
                continue
            axis.label.set(size=t.label, weight=t.weight, color=t.color)
            for item in axis.get_ticklabels():
                item.set(size=t.tick, weight=t.weight, color=t.color)
        legend = a.get_legend()
        if l.visible is False and legend:
            legend.remove()
        elif l.visible is not False:
            if (
                (l.visible or legend)
                and (l.columns or not legend or l.title is not None)
                and a.get_legend_handles_labels()[0]
            ):
                legend = a.legend(
                    ncols=l.columns or 1,
                    title=l.title,
                    loc=l.location or "best",
                    labelspacing=l.spacing,
                    handlelength=l.handle,
                )
            if legend:
                if l.location:
                    legend.set_loc(l.location)
                if l.anchor:
                    legend.set_bbox_to_anchor(l.anchor)
                legend.set_frame_on(l.frame)
                legend.get_frame().set(facecolor=l.face, edgecolor=l.edge, alpha=l.opacity)
                for label in legend.get_texts():
                    label.set(size=t.legend, weight=t.weight)
    if s.annotations:
        from ..annotations import annotate

        annotate(fig, *s.annotations)
    apply_fonts(fig, family)
