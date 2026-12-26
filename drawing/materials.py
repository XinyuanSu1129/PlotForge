"""通用剖面、纹理与斜投影块体。层厚均为画布单位，不代表特定实验。"""

from dataclasses import dataclass
import numpy as np
from .canvas import tone


@dataclass(frozen=True)
class Layer:
    label: str
    thickness: float
    color: str
    texture: str = "solid"
    code: str = ""
    density: float = 1


def texture(d, patch, layer, *, spacing=20):
    c = layer.color
    path = patch.get_path().transformed(patch.get_patch_transform())
    x, y, w, h = path.get_extents().bounds
    if spacing <= 0 or layer.density <= 0:
        raise ValueError("间距和密度应为正")
    s = spacing / layer.density

    def stroke(a, b, k=-0.25, lw=0.75):
        d.line(a, b, tone(c, k), lw, clip=True).set_clip_path(patch)

    if layer.texture in ("radial", "linear", "rough"):
        # 固定 96 点采样，不按导出 DPI 建大矩阵。Bounded raster budget.
        from matplotlib.colors import to_rgb

        yy, xx = np.mgrid[-1:1:96j, -1:1:96j]
        if layer.texture == "radial":
            field = 0.26 - 0.30 * np.hypot(xx + 0.3, yy - 0.2)
        elif layer.texture == "linear":
            field = 0.22 * yy
        else:
            field = d.rng.normal(0, 0.045, xx.shape)
        rgb = np.clip(np.array(to_rgb(c)) + field[:, :, None], 0, 1)
        img = d.image((rgb[::-1] * 255).astype("uint8"), x, y, w, h, fit="stretch", resolution=128 / max(w, h))
        img.artist.set_clip_path(patch)
    elif layer.texture in ("wave", "grid", "cross", "honeycomb", "crack"):
        from matplotlib.collections import LineCollection

        if (w / s + 1) * (h / s + 1) > 12000:
            raise ValueError("纹理过密，请增大 spacing")
        lines = []
        for yy in np.arange(y, y + h + s, s):
            if layer.texture == "wave":
                xx = np.linspace(x, x + w, 150)
                lines.append(np.c_[xx, yy + 0.2 * s * np.sin(xx * 3 / s)])
            elif layer.texture == "grid":
                lines.append([(x, yy), (x + w, yy)])
            elif layer.texture == "honeycomb":
                t = np.arange(7) * np.pi / 3
                for i, xx in enumerate(np.arange(x, x + w + s, s * np.sqrt(3) / 2)):
                    lines.append(
                        np.c_[xx + s * np.cos(t) / np.sqrt(3), yy + s * ((i % 2) / 2 + np.sin(t) / np.sqrt(3))]
                    )
        if layer.texture == "grid":
            lines.extend([[(xx, y), (xx, y + h)] for xx in np.arange(x, x + w, s)])
        if layer.texture == "cross":
            for yy in np.arange(y - w, y + h, s):
                lines.extend([[(x, yy), (x + w, yy + w)], [(x + w, yy), (x, yy + w)]])
        if layer.texture == "crack":
            for xx in np.arange(x, x + w, 3 * s):
                lines.append(np.c_[xx + d.rng.normal(0, s * 0.25, 12), np.linspace(y, y + h, 12)])
        d.layer += 1
        art = LineCollection(
            lines, colors=[tone(c, -0.32)], linewidths=0.65, transform=d.transform + d.ax.transData, zorder=d.layer
        )
        d.ax.add_collection(art, autolim=False)
        art.set_clip_path(patch)
    elif layer.texture == "brick":
        for i, yy in enumerate(np.arange(y, y + h, s)):
            stroke((x, yy), (x + w, yy), 0.68, 1.8)
            stroke((x, yy + 1), (x + w, yy + 1), -0.2, 0.45)
            for xx in np.arange(x + s * (0.6 if i % 2 else 1.6), x + w, 2.1 * s):
                stroke((xx, yy), (xx, yy + s), 0.65, 1.5)
    elif layer.texture == "hatch":
        for yy in np.arange(y - w, y + h, s * 0.7):
            stroke((x, yy), (x + w, yy + w * 0.62))
    elif layer.texture == "fibers":
        for yy in np.arange(y, y + h, s * 0.24):
            stroke((x, yy), (x + w, yy + d.rng.normal()), -0.14, 0.45)
    elif layer.texture in ("grain", "crystal", "pores"):
        d.grains(
            patch,
            int(w * h * layer.density / 36),
            [tone(c, k) for k in (-0.28, -0.12, 0.22, 0.6)],
            size=(0.65, 2.7),
            facets=layer.texture == "crystal",
            alpha=0.72,
        )
    elif layer.texture != "solid":
        raise ValueError(f"未知纹理 {layer.texture}")


def section(d, origin, layers, *, length=300, vertical=True, gap=0, spacing=25, labels=True, edge="#534b43"):
    """纵向剖面从左向右，横向从下向上。返回每层的形状，方便继续裁剪。"""
    x, y = origin
    patches = []
    for layer in layers:
        t = layer.thickness
        if t <= 0:
            raise ValueError("层厚须大于零")
        w, h = (t, length) if vertical else (length, t)
        p = d.rect(x, y, w, h, layer.color)
        texture(d, p, layer, spacing=spacing)
        d.rect(x, y, w, h, "none", edge, 0.65)
        if labels:
            pos = (x + w / 2, y + h + 19) if vertical else (x + w + 24, y + h / 2)
            d.text(*pos, layer.code or layer.label, 14, fontweight="bold")
        patches.append(p)
        if vertical:
            x += t + gap
        else:
            y += t + gap
    return patches


def block(
    d,
    origin,
    layers,
    *,
    width=212,
    depth=84,
    slope=0.24,
    rise=0.66,
    gap=0,
    shadow=True,
    edge="#554639",
    top_texture=True,
):
    """平行投影。origin 是最前下角，层自下而上，可用 gap 做爆炸图。"""
    x, y = origin
    dx, dy = width, width * slope
    bx, by = -depth, depth * rise
    if shadow:
        d.shadow(x + (dx + bx) / 2, y + dy * 0.78, 1.1 * (dx - bx), dy + by, 0.22)
    faces = []
    for layer in layers:
        h = layer.thickness
        c = layer.color
        if h <= 0:
            raise ValueError("层厚须大于零")

        def face(u, v, shade):
            p = d.poly([(x, y), (x + u, y + v), (x + u, y + v + h), (x, y + h)], tone(c, shade), edge, 0.48)
            if layer.texture in ("grain", "crystal", "pores", "fibers"):
                texture(d, p, layer)
            return p

        left = face(bx, by, -0.23)
        right = face(dx, dy, -0.09)
        y += h
        top = d.poly([(x, y), (x + dx, y + dy), (x + dx + bx, y + dy + by), (x + bx, y + by)], c, edge, 0.5)
        # 假设顶面两边正交、视图无滚转，反推投影前的宽深比。
        # Orthographic foreshortening cancels when recovering the two edge lengths.
        if width > 0 and depth > 0 and slope > 0 and rise > 0:
            top._plotforge_aspect = width / depth * np.sqrt(slope / rise)
        if top_texture:
            texture(d, top, layer)
        d.line((x, y), (x + dx, y + dy), tone(c, 0.45), 0.85)
        faces.append((left, right, top))
        y += gap
    return faces
