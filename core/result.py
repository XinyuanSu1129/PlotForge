"""保留每一次调用的独立结果，多图输出同时提供 figures。"""

from dataclasses import dataclass
from pathlib import Path
from .edit import ChartEdit
from itertools import count
from ..styles.fonts import font_context, apply_fonts


def save(fig, path, *, dpi=300, transparent=False, tight=True, padding=0.1, metadata=None):
    """保留已有文件。metadata 按目标格式传给 Matplotlib，例如 PNG 的 Description。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fmt = path.suffix[1:].lower()
    if fmt not in fig.canvas.get_supported_filetypes():
        raise ValueError(f"请给出有效扩展名，收到 {fmt}")
    for i in count():
        dst = path if not i else path.with_stem(f"{path.stem}_{i}")
        try:
            stream = dst.open("xb")
        except FileExistsError:
            continue
        try:
            with stream, font_context(getattr(fig, "_plotforge_family", None)):
                apply_fonts(fig)
                fig.savefig(
                    stream,
                    format=fmt,
                    dpi=dpi,
                    transparent=transparent,
                    bbox_inches="tight" if tight else None,
                    pad_inches=padding,
                    metadata=metadata,
                )
        except Exception:
            dst.unlink(missing_ok=True)
            raise
        return dst


@dataclass
class PlotResult(ChartEdit):
    figures: tuple
    data: dict
    statistics: object
    saved_paths: tuple

    export: object = None

    @property
    def figure(self):
        return self.figures[-1] if self.figures else None

    @property
    def axes(self):
        return self.figure.axes if self.figure else []

    @property
    def artists(self):
        return [
            item
            for ax in self.axes
            for item in [*ax.lines, *ax.collections, *ax.patches, *ax.texts, *ax.images, *ax.artists]
        ]

    def annotate(self, *marks):
        from ..annotations import annotate

        return annotate(self.figure, *marks)

    def save(self, path, **kw):
        if self.export:
            out = self.export
            kw = dict(
                dict(dpi=out.dpi or 300, transparent=out.transparent, tight=out.tight, padding=out.padding), **kw
            )
        dst = save(self.figure, path, **kw)
        self.saved_paths += (dst,)
        return dst
