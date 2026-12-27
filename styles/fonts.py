"""Shared typography: Latin, digits and mathematical glyphs in Times New Roman;
Chinese in a locally installed Song-style face. No silent family substitution."""
from functools import lru_cache
from pathlib import Path
import re
from contextlib import contextmanager
import os
import tempfile
import matplotlib as mpl
from matplotlib import font_manager
from matplotlib.text import Text

SONG_FAMILIES = ("SimSun", "Songti SC", "SimSong", "STSong", "宋体")
LATIN = "Times New Roman"


@lru_cache(maxsize=1)
def _register_songti_faces():
    """A macOS TTC path can incorrectly select its first (Black) face.

    Register only the locally installed regular and bold faces in Matplotlib's
    font cache. Never bundle system font files with PlotForge.
    """
    from matplotlib.ft2font import FT2Font
    path = Path(font_manager.findfont(font_manager.FontProperties(
        family=["Songti SC"], weight="normal"), fallback_to_default=False))
    if path.suffix.lower() != ".ttc":
        return
    from fontTools.ttLib import TTCollection
    collection = TTCollection(str(path), lazy=True)
    selected = []
    try:
        for face in collection.fonts:
            names = face["name"]
            if names.getDebugName(16) != "Songti SC" and names.getDebugName(1) != "Songti SC":
                continue
            weight = face["OS/2"].usWeightClass
            if weight not in (400, 700) or face["OS/2"].fsType & 2:
                continue
            cache = Path(mpl.get_cachedir()) / "plotforge-fonts"
            cache.mkdir(parents=True, exist_ok=True)
            suffix = ".otf" if face.sfntVersion == "OTTO" else ".ttf"
            dest = cache / f"Songti-SC-{weight}-{path.stat().st_mtime_ns}{suffix}"
            if not dest.is_file():
                fd, temp = tempfile.mkstemp(suffix=suffix, dir=cache)
                os.close(fd)
                try:
                    face.save(temp)
                    os.replace(temp, dest)
                finally:
                    Path(temp).unlink(missing_ok=True)
            ft = FT2Font(str(dest))
            if ft.family_name != "Songti SC":
                raise RuntimeError(f"Songti SC 字面校验失败: {ft.family_name}")
            font_manager.fontManager.addfont(str(dest))
            selected.extend(e for e in font_manager.fontManager.ttflist if e.fname == str(dest))
    finally:
        collection.close()
    if selected:
        # Prefer verified standalone faces over ambiguous TTC paths with equal weights.
        manager = font_manager.fontManager
        preferred = {e.fname for e in selected}
        manager.ttflist[:] = selected + [e for e in manager.ttflist if e.fname not in preferred]
        manager._findfont_cached.cache_clear()


def families(english=None, chinese=None):
    """Return verified default family order; report missing system fonts."""
    names = set(font_manager.get_font_names())
    chinese = chinese or next((s for s in SONG_FAMILIES if s in names), None)
    if english not in (None, LATIN) or chinese not in SONG_FAMILIES or not {LATIN, chinese} <= names:
        raise ValueError("请安装 Times New Roman 和宋体（SimSun 或 Songti SC）并刷新 Matplotlib 字体缓存")
    if chinese == "Songti SC":
        try:
            _register_songti_faces()
        except (OSError, RuntimeError, ImportError) as exc:
            raise RuntimeError("无法准备 Songti SC 的正常/粗体字面；请检查本机宋体与 Matplotlib 缓存目录权限") from exc
    return [LATIN, chinese]


def font_rc(family=None):
    """Local mathtext settings apply at rendering, not only Text creation."""
    return {
        "font.family": list(family or families()),
        "mathtext.fontset": "custom",
        **{"mathtext."+key: LATIN+value for key,value in {
            "rm":"", "it":":italic", "bf":":bold", "bfit":":bold:italic",
            "sf":"", "tt":"", "cal":"",
        }.items()},
        "mathtext.fallback": None,
        "pdf.fonttype": 42,
        "svg.fonttype": "path",
    }


@contextmanager
def font_context(family=None):
    """Scoped typography for custom matplotlib drawing and export."""
    with mpl.rc_context(font_rc(family)):
        yield


SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎", "0123456789+-=()")
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾", "0123456789+-=()")
SCRIPT_RE = re.compile("[₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎]+|[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾]+")
DOLLAR_RE = re.compile(r"(?<!\\)\$")


def normalize_scripts(value):
    """Use TNR mathtext script glyphs for Unicode superscripts/subscripts.

    Only presentation strings change; scientific data remain untouched.
    Existing mathtext delimiters are respected.
    """
    if not SCRIPT_RE.search(value):
        return value
    if len(DOLLAR_RE.findall(value)) % 2:
        value = DOLLAR_RE.sub(lambda m: r"\$", value)
    parts = re.split(r"((?<!\\)\$)", value)
    inside = False
    for i, part in enumerate(parts):
        if part == "$":
            inside = not inside
            continue
        def replace(match):
            run = match.group()
            is_sub = ord(run[0]) in SUB
            script = "_" if is_sub else "^"
            ordinary = run.translate(SUB if is_sub else SUP)
            expression = script+r"{\mathrm{"+ordinary+"}}"
            return expression if inside else "$"+"{}"+expression+"$"
        parts[i] = SCRIPT_RE.sub(replace, part)
    return "".join(parts)


class _MixedRenderer:
    """A renderer adapter for baseline shifts and mixed CJK/math fragments.

    Plain text stays in Matplotlib's normal fallback renderer, so Han glyphs
    use Songti. The smaller superscript/subscript runs are ordinary TNR glyphs,
    not Unicode symbols that may be absent in the installed Times New Roman.
    """
    def __init__(self, renderer):
        self.renderer = renderer.renderer if isinstance(renderer, _MixedRenderer) else renderer

    def __getattr__(self, name):
        return getattr(self.renderer, name)

    @staticmethod
    def _mixed(value, ismath):
        return ismath != "TeX" and (SCRIPT_RE.search(value) is not None or
               ismath and re.search(r"[\u3400-\u9fff\uf900-\ufaff]", value) is not None)

    def _runs(self, value, props, ismath):
        # Math fragments have their own parser, while normal runs retain glyph fallback.
        chunks = []
        if ismath:
            parts = re.split(r"((?<!\\)\$)", value)
            inside = False
            for part in parts:
                if part == "$":
                    inside = not inside
                elif part:
                    chunks.append((part, inside))
        else:
            chunks = [(value, False)]
        base = self.renderer.points_to_pixels(props.get_size_in_points())
        for chunk, math in chunks:
            if math:
                yield normalize_scripts("$"+chunk+"$"), props, True, 0.0
                continue
            last = 0
            for match in SCRIPT_RE.finditer(chunk):
                if last < match.start():
                    yield chunk[last:match.start()].replace(r"\$", "$"), props, False, 0.0
                run = match.group()
                sub = ord(run[0]) in SUB
                small = props.copy()
                small.set_family([LATIN])
                small.set_size(props.get_size_in_points() * .72)
                yield run.translate(SUB if sub else SUP), small, False, (-.20 if sub else .39)*base
                last = match.end()
            if last < len(chunk):
                yield chunk[last:].replace(r"\$", "$"), props, False, 0.0

    def get_text_width_height_descent(self, s, prop, ismath):
        if not self._mixed(s, ismath):
            return self.renderer.get_text_width_height_descent(s, prop, ismath)
        width = ascent = descent = 0.0
        for text, properties, math, shift in self._runs(s, prop, ismath):
            w, h, d = self.renderer.get_text_width_height_descent(text, properties, math)
            width += w
            ascent = max(ascent, h-d+shift)
            descent = max(descent, d-shift)
        return width, ascent+descent, descent

    def draw_text(self, gc, x, y, s, prop, angle, ismath=False, mtext=None):
        if not self._mixed(s, ismath):
            return self.renderer.draw_text(gc, x, y, s, prop, angle, ismath=ismath, mtext=mtext)
        from math import sin, cos, radians
        theta = radians(angle)
        dx = 0.0
        sign = -1 if self.renderer.flipy() else 1
        for text, properties, math, shift in self._runs(s, prop, ismath):
            xx = x+dx*cos(theta)-shift*sin(theta)
            yy = y+sign*(dx*sin(theta)+shift*cos(theta))
            self.renderer.draw_text(gc, xx, yy, text, properties, angle, ismath=math, mtext=None)
            dx += self.renderer.get_text_width_height_descent(text, properties, math)[0]


def _adapt_mixed_text(artist):
    """Adapt only this text artist, preserving native Text/Annotation/Text3D logic."""
    if getattr(artist, "_plotforge_mixed_text", False):
        return
    from types import MethodType
    native_layout = artist.__class__._get_layout
    native_draw = artist.__class__.draw

    def layout(self, renderer):
        return native_layout(self, _MixedRenderer(renderer))

    def draw(self, renderer):
        return native_draw(self, _MixedRenderer(renderer))

    artist._get_layout = MethodType(layout, artist)
    artist.draw = MethodType(draw, artist)
    artist._plotforge_mixed_text = True


@lru_cache(maxsize=128)
def _file_face(path):
    """Check an explicitly supplied font rather than discarding valid face metadata."""
    from matplotlib.ft2font import FT2Font
    try:
        face=FT2Font(path)
        weight=(face.get_sfnt_table("OS/2") or {}).get("usWeightClass",400)
        return face.family_name, face.style_name, weight
    except (OSError, RuntimeError, ValueError):
        return None, "", 400


def _preserve_file(props, value, family):
    path=props.get_file()
    if not path:
        return False
    face, style, weight = _file_face(str(path))
    if face not in family:
        return False
    has_han=bool(re.search(r"[\u3400-\u9fff\uf900-\ufaff]",value))
    has_latin=bool(re.search(r"[A-Za-z0-9\u0370-\u03ff]",value) or SCRIPT_RE.search(value))
    # A single-face file is valid only if it covers the intended script.
    keep=(face==LATIN and not has_han) or (face!=LATIN and not has_latin)
    if weight != 400 and props.get_weight() in ("normal",400):
        props.set_weight(weight)
    if props.get_style()=="normal" and ("italic" in style.lower() or "oblique" in style.lower()):
        props.set_style("italic")
    return keep


def style_text(artist, family=None):
    """Keep original string, size/weight/style; apply correct families and math layout."""
    family = list(family or families())
    props = artist.get_fontproperties()
    if props.get_family() != family or props.get_file() is not None:
        props = props.copy()
        if not _preserve_file(props, str(artist.get_text()), family):
            props.set_file(None)
        props.set_family(family)
        artist.set_fontproperties(props)
    if artist.get_math_fontfamily() != "custom":
        artist.set_math_fontfamily("custom")
    value = artist.get_text()
    if isinstance(value, str) and not artist.get_usetex() and (
            SCRIPT_RE.search(value) or "$" in value and re.search(r"[\u3400-\u9fff\uf900-\ufaff]",value)):
        _adapt_mixed_text(artist)
    return artist


def apply_fonts(fig, family=None):
    """Set typography for live Text, including annotations, insets and colorbars.

    Existing image pixels are not changed. Reapply before export to catch
    artists added after the original figure was decorated.
    """
    family = list(family or getattr(fig, "_plotforge_family", None) or families())
    fig._plotforge_family = family
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis, getattr(ax, "zaxis", None)):
            if axis is not None:
                axis.get_major_ticks()
                axis.get_minor_ticks()
    for item in fig.findobj(Text):
        style_text(item, family)
    return fig
