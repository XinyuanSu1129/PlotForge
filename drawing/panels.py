"""四种可拆分的流程示意。每个场景占用 320 × 230 逻辑单位。"""

from .components import dish, mineral, lens, mortar, sieve, bottle, brush, BLUE, SAND
from .materials import block, Layer


def specimen(d):
    dish(d, (139, 95), width=244, ratio=0.48, depth=18, count=0)
    mineral(d, (131, 103), width=192)
    lens(d, (253, 173), radius=44, source=(169, 112))


def milling(d):
    mortar(d, (81, 106), scale=0.82)
    d.arrow((159, 107), (188, 107), size=11)
    sieve(d, (249, 139), scale=0.82)


def separation(d):
    dish(d, (71, 116), width=130, colors=BLUE + SAND, count=176, size=(1.7, 4))
    dish(d, (249, 116), width=130, count=176, size=(1.7, 4))
    d.arrow((141, 113), (179, 113), size=11)
    d.arrow((160, 96), (160, 50), size=10, color="#b98955", linestyle="--")
    for i in range(13):
        x, y = d.rng.uniform([137, 27], [183, 42])
        d.poly([(x - 3, y), (x, y + 3), (x + 4, y - 1), (x, y - 2)], SAND[i % 3])


def coating(d):
    bottle(d, (43, 99), scale=0.8)
    dish(d, (57, 47), width=99, count=100, size=(1.3, 3.3))
    block(
        d,
        (151, 36),
        [
            Layer("基底", 38, "#c0a07c", "grain"),
            Layer("底层", 11, "#f6e5bf"),
            Layer("涂层", 6, "#1a6194", "crystal", density=0.45),
        ],
        width=155,
        depth=52,
        slope=0.2,
    )
    brush(d, (186, 132), scale=0.90, angle=40)
