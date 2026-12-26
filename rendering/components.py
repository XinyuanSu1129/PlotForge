"""常用说明图组件。尺寸使用统一的场景单位，均返回可逐个修改的物体。"""

from .geometry import box, cylinder, lathe
from .materials import Material


def block(layers, *, width=5, depth=3.5, origin=(0, 0, 0), gap=0, bevel=0.012, top=None):
    """按自下而上的 (名称, 厚度, 材质) 建立分层样块，origin 为底面中心。"""
    if not layers or gap < 0:
        raise ValueError("需要非空层列表和非负间距")
    x, y, z = origin
    bodies = []
    for name, h, mat in layers:
        bodies.append(
            box(
                (width, depth, h),
                material=mat,
                name=name,
                center=(x, y, z + h / 2),
                bevel=min(h * 0.23, bevel),
                top=top if len(bodies) == len(layers) - 1 else None,
            )
        )
        z += h + gap
    return bodies


def dish(center=(0, 0, 0), *, radius=1, height=0.24, wall=0.055, material="#b7d7dc"):
    """浅皿，center 为底面中心，wall 控制底厚与壁厚。"""
    r, h, t = radius, height, wall
    if not 0 < t < min(h, r / 2):
        raise ValueError("壁厚需要小于皿高和半径的一半")
    return lathe(
        [
            (0, 0),
            (r - t, 0),
            (r, t),
            (r, h - t * 0.4),
            (r - 0.5 * t, h),
            (r - t, h - t * 0.4),
            (r - t, 1.5 * t),
            (r - 1.5 * t, t),
            (0, t),
        ],
        center=center,
        material=material,
        name="Dish",
    )


def mortar(center=(0, 0, 0), *, radius=1, material="#dde3df", pestle=True, angle=32):
    """研钵与可选研杵。angle 为研杵自竖直方向向右倾斜的角度。"""
    r = radius
    x, y, z = center

    def profile(points):
        return [(a * r, b * r) for a, b in points]

    objects = [
        lathe(
            profile(
                [
                    (0, 0),
                    (0.55, 0),
                    (0.64, 0.04),
                    (0.64, 0.13),
                    (0.53, 0.17),
                    (0.78, 0.32),
                    (0.96, 0.59),
                    (1, 0.84),
                    (0.98, 0.88),
                    (0.87, 0.88),
                    (0.83, 0.63),
                    (0.67, 0.43),
                    (0.42, 0.29),
                    (0.16, 0.24),
                    (0, 0.24),
                ]
            ),
            material=material,
            center=center,
            name="Mortar",
        )
    ]
    if pestle:
        objects.append(
            lathe(
                profile(
                    [
                        (0, 0),
                        (0.15, 0.04),
                        (0.20, 0.15),
                        (0.19, 0.35),
                        (0.11, 0.63),
                        (0.12, 1.72),
                        (0.1, 1.78),
                        (0, 1.8),
                    ]
                ),
                material=material,
                rotation=(0, angle, 0),
                center=(x, y, z + 0.245 * r),
                name="Pestle",
            )
        )
    return objects


def bottle(center=(0, 0, 0), *, radius=0.55, height=1.65, material="#b8d3d2", cap="#375965"):
    """带肩试剂瓶，cap=None 时省略瓶盖。"""
    x, y, z = center
    neck = 0.63 * radius
    shape = [
        (0, 0),
        (0.9, 0),
        (1, 0.04),
        (1, 0.72),
        (0.97, 0.78),
        (0.63, 0.85),
        (0.63, 0.96),
        (0.54, 0.96),
        (0.54, 0.85),
        (0.90, 0.75),
        (0.90, 0.06),
        (0, 0.06),
    ]
    objects = [
        lathe([(radius * r, height * h) for r, h in shape], center=center, material=material, name="Bottle")
    ]
    if cap:
        objects.append(
            cylinder(
                neck * 1.1, 0.13 * height, center=(x, y, z + 0.935 * height), material=cap, bevel=0.02, name="Cap"
            )
        )
    return objects


def brush(tip=(0, 0, 0), *, length=2, angle=53, azimuth=0, handle="#bc8556", paint="#225f92"):
    """毛笔，以笔尖为原点。angle 从竖直方向起算，azimuth 为水平旋转角。"""

    def part(name, color, profile):
        return lathe(
            [(r * length, h * length) for r, h in profile],
            sides=24,
            center=tip,
            rotation=(0, angle, azimuth),
            name=name,
            material=color,
        )

    return [
        part("Brush", paint, [(0, 0), (0.032, 0.08), (0.036, 0.135), (0.026, 0.18), (0, 0.18)]),
        part(
            "Ferrule",
            Material("#a8b4b7", metallic=0.85, roughness=0.27),
            [(0, 0.17), (0.029, 0.17), (0.029, 0.26), (0, 0.26)],
        ),
        part("Handle", handle, [(0, 0.26), (0.027, 0.26), (0.021, 0.99), (0.017, 1), (0, 1)]),
    ]


def sieve(center=(0, 0, 0), *, radius=1, height=0.28, pitch=0.13, wire=0.009, material="#91a9ad"):
    """筛框与交叉筛网。pitch 为网距，wire 为筛丝半径。"""
    import math

    x, y, z = center
    r = radius
    if not 0 < 2 * wire < pitch <= radius:
        raise ValueError("筛丝直径须小于网距，网距不能大于筛框半径")
    result = [
        lathe(
            [(r, 0), (r, height), (r - 0.04, height), (r - 0.04, 0), (r, 0)],
            center=center,
            material=material,
            name="Rim",
        )
    ]
    n = int(r / pitch)
    for i in range(-n, n + 1):
        a = i * pitch
        if abs(a) >= r:
            continue
        length = 2 * math.sqrt(r * r - a * a)
        result.extend(
            [
                cylinder(
                    wire, length, sides=6, center=(x + a, y, z + wire), rotation=(90, 0, 0), material=material
                ),
                cylinder(
                    wire, length, sides=6, center=(x, y + a, z + 3 * wire), rotation=(0, 90, 0), material=material
                ),
            ]
        )
    return result
