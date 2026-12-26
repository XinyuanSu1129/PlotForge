"""四角定位、像素方向、裁切与分组回归测试。"""

import numpy as np
import pytest
from PIL import Image

from plotforge import Drawing, Layer
from plotforge.drawing import block

colors = [(220, 12, 10), (0, 140, 35), (20, 55, 235), (250, 180, 50)]
corners = [(0, 0), (80, 0), (80, 60), (0, 60)]


def chart():
    a = np.empty((60, 80, 3), dtype=np.uint8)
    a[:30, :40], a[:30, 40:], a[30:, 40:], a[30:, :40] = colors
    return a


def rendered(d):
    d.figure.canvas.draw()
    return np.asarray(d.figure.canvas.buffer_rgba())


def check(d, layer):
    pixels = rendered(d)
    for (u, v), rgb in zip([(20, 15), (60, 15), (60, 45), (20, 45)], colors):
        x, y = layer.point(u, v)
        assert np.allclose(pixels[-1 - int(y), int(x), :3], rgb, atol=2)


def test_perspective(tmp_path):
    d = Drawing(300, 200)
    quad = [(70, 174), (245, 154), (290, 15), (14, 45)]
    layer = d.surface_image(chart(), quad, fit="stretch")
    for xy, corner in zip(corners, quad):
        assert np.allclose(layer.point(*xy), corner)
    # 投影中心等于对角线交点，通常不同于四个顶点的算术平均。
    a, b, c, e = np.array(quad)
    k = np.linalg.solve(np.column_stack([c - a, b - e]), b - a)[0]
    assert np.allclose(layer.uv(0.5, 0.5), a + k * (c - a))
    check(d, layer)
    assert tuple(rendered(d)[32, 22, :3]) == (255, 255, 255)
    assert "<image" in d.save(tmp_path / "test.svg").read_text()
    assert d.save(tmp_path / "test.pdf").read_bytes().startswith(b"%PDF")
    with Image.open(d.save(tmp_path / "test.png", transparent=True)) as im:
        assert im.getpixel((0, 0))[3] == 0


@pytest.mark.parametrize("slope,rise", [(0.12, 0.68), (0.3, 1.0)])
def test_block(slope, rise):
    d = Drawing(300, 240)
    with d.group("block", origin=(95, 33), angle=8, scale=1.1):
        faces = block(
            d,
            (0, 0),
            [Layer("底", 25, "#aaeecc"), Layer("表", 5, "#ffeeaa")],
            width=140,
            depth=58,
            slope=slope,
            rise=rise,
        )
    layer = d.surface_image(Image.fromarray(chart()), faces[-1][2], fit="stretch")
    p = faces[-1][2]
    assert np.allclose(
        d.ax.transData.transform(layer.corners), p.get_transform().transform(p.get_xy()[[3, 2, 1, 0]])
    )
    check(d, layer)


def test_flat_image(tmp_path):
    src = tmp_path / "source.png"
    Image.fromarray(chart()).save(src)
    original = src.read_bytes()
    d = Drawing(250, 200)
    with d.group("a", origin=(5, 15)):
        layer = d.image(src, 15, 5, 180, 130, angle=11, flip_x=True, flip_y=True)
    check(d, layer)
    d.visible("a", False)
    assert not layer.artist.get_visible()
    assert original == src.read_bytes()


def test_fit_and_crop():
    d = Drawing(300, 200)
    a = d.image(chart(), 0, 0, 100, 100, fit="cover", align=(1, 0))
    assert np.allclose(a.point(20, 0), (0, 100))
    b = d.image(chart(), 100, 0, 100, 100, fit="contain", align=(0, 1))
    assert np.allclose(b.point(0, 0), (100, 75))
    c = d.image(chart(), 200, 0, w=100, crop=(0.5, 0.5, 1, 1), units="relative", mask="circle")
    assert np.allclose(c.point(40, 30), (200, 75))
    data = rendered(d)
    assert np.array_equal(data[-70, 206, :3], [255] * 3)
    assert np.array_equal(data[-38, 250, :3], colors[2])
    assert np.array_equal(data[-90, 130, :3], [255] * 3)


def test_polygon_mask_and_transparency():
    d = Drawing(100, 100)
    d.image(np.zeros((50, 50), dtype=np.uint8), 0, 0, 100, 100, mask=[(0, 0), (1, 0), (0, 1)], alpha=0.5)
    data = rendered(d)
    assert np.allclose(data[10, 10, :3], 127, atol=1)
    assert np.all(data[90, 90, :3] == 255)


@pytest.mark.parametrize(
    "kw",
    [
        dict(crop=(-1, 0, 1, 1)),
        dict(crop=(1, 0, 0, 1)),
        dict(align=(1, 2)),
        dict(units="cm"),
        dict(fit="fill"),
        dict(alpha=2),
        dict(resolution=0),
        dict(mask="bad"),
    ],
)
def test_bad_image(kw):
    d = Drawing()
    with pytest.raises(ValueError):
        d.image(chart(), 0, 0, **kw)
    assert not d.ax.images


def test_bad_face():
    with pytest.raises(ValueError):
        Drawing().surface_image(chart(), [(0, 0), (50, 50), (0, 50), (50, 0)])
