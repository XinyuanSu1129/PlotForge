"""说明图组件。部件采用局部坐标，支持嵌套缩放、旋转与分组显示。"""

import numpy as np
from .materials import block, Layer

BLUE = ("#144372", "#196591", "#247eb5", "#63a3be", "#1b527e")
SAND = ("#b4834c", "#e8ca93", "#f0e6cd")
INK = "#476b75"
TEAL = "#197778"


def dish(d, center, *, width=160, ratio=0.44, depth=14, colors=BLUE, count=175, size=(2, 5), rim="#c7dcdb"):
    """浅皿的 center 位于上口中心。count=0 绘制空皿。"""
    x, y = center
    w = width
    h = w * ratio
    d.shadow(x, y - depth - 4, w * 1.16, h * 0.96)
    d.oval(x, y - depth, w, h, "#89a9ad", INK)
    d.rect(x - w / 2, y - depth, w, depth, "#89a9ad")
    for k in [-1, 1]:
        d.line((x + k * w / 2, y - depth), (x + k * w / 2, y), INK, 0.85)
    d.oval(x, y, w, h, "#f2f8f5", INK)
    p = d.oval(x, y, w * 0.9, h * 0.8, rim, "#aac7c8", 0.6)
    if count:
        d.grains(p, count, colors, size=size)
    return p


def mineral(d, center, *, width=180, colors=BLUE, vein="#ead4a5"):
    """矿物断面。外轮廓和脉络分别独立绘制。"""
    x, y = center
    with d.group("mineral", origin=center, scale=width / 180):
        pts = [
            (-89, 2),
            (-67, 26),
            (-38, 31),
            (-14, 22),
            (12, 34),
            (67, 23),
            (89, -2),
            (70, -20),
            (28, -30),
            (-9, -23),
            (-50, -31),
            (-80, -18),
        ]
        d.poly([(a, b - 8) for a, b in pts], "#123552", "#143c53")
        p = d.poly(pts, "#195d90", "#123c5d")
        d.grains(p, 620, colors + SAND[:1], size=(1.3, 4.3))
        for line in [
            [(-83, -6), (-49, 9), (-25, 3), (-4, 12), (24, -4), (63, 7), (78, 0)],
            [(24, -4), (21, -13), (31, -25)],
        ]:
            d.path(line, [1] + [2] * (len(line) - 1), edge=vein, lw=1.6)
    return p


def lens(d, center, *, radius=42, source=None, colors=BLUE + SAND, count=64, edge=TEAL):
    """示意放大窗，按指定颗粒组成重新绘制，不用于定量图像放大。"""
    x, y = center
    r = radius
    if source:
        for a in (195, 265):
            t = np.deg2rad(a)
            d.line(source, (x + r * np.cos(t), y + r * np.sin(t)), edge, 0.9)
    p = d.oval(x, y, 2 * r, 2 * r, "#f9fbf7", edge, 1.65)
    d.grains(p, count, colors, size=(r * 0.045, r * 0.15))
    return p


def mortar(d, center, *, scale=1, colors=BLUE + SAND, pestle=True):
    """弧形研钵与研杵，路径中的 4 为三次贝塞尔控制点。"""
    with d.group("mortar", origin=center, scale=scale):
        d.shadow(0, -55, 185, 52)
        d.path([(-89, 0), (-80, -92), (80, -92), (89, 0)], [1, 4, 4, 4], "#a1b9ba", INK)
        d.path([(-72, -20), (-57, -47), (-38, -53), (-26, -54)], [1, 4, 4, 4], edge="#d6e6e4", lw=2)
        d.oval(0, 0, 178, 76, "#edf3ef", INK)
        d.oval(0, 0, 149, 56, "#93b2b6", INK, 0.65)
        p = d.oval(0, -5, 140, 44, "#cedfdd")
        d.grains(p, 110, colors, size=(2, 5))
        if pestle:
            with d.group("pestle", origin=(0, -4), angle=-33):
                d.rect(-10, 0, 20, 120, "#afc8c9", INK, r=9)
                d.rect(-6, 12, 4, 99, "#edf6f3", r=2)
                d.oval(0, 4, 21, 9, "#88a6ad", INK, 0.5)


def sieve(d, center, *, scale=1, pitch=12, colors=BLUE):
    """双向交织网与筛下粉末。pitch 控制网距。"""
    with d.group("sieve", origin=center, scale=scale):
        dish(d, (0, -90), width=144, ratio=0.29, depth=6, count=0, rim="#74a6bf")
        for x, y in d.rng.uniform([-47, -78], [47, -29], (32, 2)):
            d.oval(x, y, 3, 2, colors[0])
        clip = dish(d, (0, 0), width=160, ratio=0.36, count=0)
        if pitch <= 0:
            raise ValueError("网距必须为正")
        for x in np.arange(-110, 111, pitch):
            for sign in [-1, 1]:
                d.line((x, -30), (x + sign * 48, 30), "#72949a", 0.55, clip=True).set_clip_path(clip)
        d.grains(clip, 44, colors + SAND, size=(1.5, 4))


def bottle(d, origin, *, scale=1, liquid="#e3bd75", level=0.55):
    """透明瓶壁、液面、带防滑纹的瓶盖，level 取 0 到 1。"""
    if not 0 <= level <= 1:
        raise ValueError("液位须在 0 到 1 之间")
    with d.group("bottle", origin=origin, scale=scale):
        d.shadow(0, 0, 92, 24)
        d.rect(-37, 0, 74, 95, "#e3efee", INK, r=9)
        if level:
            d.rect(-32, 6, 64, 82 * level, liquid, r=min(5, level * 36))
            d.oval(0, 6 + 82 * level, 64, 9, "#f6e5bb")
        d.rect(-29, 10, 4, 68, "white", r=2, alpha=0.76)
        d.rect(-34, 88, 68, 21, "#356574", INK, r=4)
        for i in range(-26, 27, 7):
            d.line((i, 91), (i, 106), "#73969b", 0.8)


def brush(d, tip, *, scale=1, angle=36, paint="#185487"):
    with d.group("brush", origin=tip, angle=angle, scale=scale):
        d.poly([(34, -7), (146, -4), (151, 0), (146, 4), (34, 7)], "#cc975d", "#805635")
        d.line((48, 3), (145, 1), "#eed4a6", 1)
        d.poly([(0, -11), (24, -9), (24, 9), (3, 13)], "#b28251", "#825232")
        d.poly([(0, -11), (10, -10), (8, 11), (3, 13)], paint)
        for j in range(-7, 9, 4):
            d.line((7, j), (23, j * 0.76), "#754527", 0.55)
        d.poly([(21, -10), (42, -7), (42, 7), (21, 10)], "#95b8bf", INK)
        d.line((22, 4), (41, 3), "white", 1.4)


def node(d, center, label, *, width=130, height=52, face="#edf6f4", edge=TEAL, size=13, radius=8):
    x, y = center
    d.rect(x - width / 2, y - height / 2, width, height, face, edge, r=radius)
    return d.text(x, y, label, size, edge, fontweight="bold")
