"""三维接口回归检查。默认仅做无后端测试，设置 PLOTFORGE_TEST_RENDER=1 才渲染小图。"""

import os
from pathlib import Path

import numpy as np
import pytest
from PIL import Image
from plotforge.rendering import (
    Camera,
    Light,
    Material,
    Render,
    Scene,
    Texture,
    block,
    box,
    cylinder,
    dish,
    mesh,
    particles,
    sphere,
    surface,
)


def test_texture_and_rotation():
    data = np.zeros((100, 200, 3), dtype=np.uint8)
    data[:, :100, 0] = 255
    tex = Texture(data, crop=(0.1, 0, 0.9, 1), units="relative", flip_x=True, limit=50)
    im, offset, span = tex.prepare(1)
    assert im.size == (50, 50) and im.getpixel((47, 28))[0] == 255
    assert np.allclose(offset, (50, 0)) and np.allclose(span, (100, 100))
    part = box((2, 2, 1), rotation=(0, 0, 90), center=(1, 1, 0.5), top=Material(texture=tex))
    assert np.allclose(part.pixel(50, 0), (0, 2, 1))
    with pytest.raises(ValueError):
        part.pixel(0, 0)


def test_components():
    layers = block([("甲", 0.4, "#888888"), ("乙", 0.2, "#eeeeee")], gap=0.1)
    assert np.allclose(layers[-1].point(0.5, 0.5), (0, 0, 0.7))
    tool = cylinder(0.1, 1)
    drilled = layers[0].cut(tool)
    assert not layers[0].cuts and drilled.cuts[0][1] == tool
    grains = particles(count=40, seed=9)
    assert len(grains) == 3 and grains == particles(count=40, seed=9)
    assert sum(len(g.data["vertices"]) for g in grains) == 40 * 6
    assert len(Scene().add(dish(), grains, layers).bodies) == 6
    assert len(surface([0, 1], [0, 1], [[0, 0], [0, 1]]).data["faces"]) == 1


@pytest.mark.parametrize(
    "factory",
    [
        lambda: box((2, -1, 1)),
        lambda: Material(roughness=1.9),
        lambda: Camera(projection="bad"),
        lambda: Light(kind="laser"),
        lambda: mesh([(0, 0, 0)], [(1, 2, 3)]),
        lambda: particles(count=0),
        lambda: Scene().render(),
        lambda: Scene().add(sphere()).render(samples=0),
    ],
)
def test_bad_input(factory):
    with pytest.raises(ValueError):
        factory()


def test_annotation_export(tmp_path):
    result = Render(Image.new("RGBA", (480, 300)), np.eye(4), True)
    assert np.allclose(result.project((0, 0, 0)), (500, 312.5))
    with pytest.raises(ValueError):
        result.project((0, 0, 2))
    result.dimension((0, 0, 0), (0.3, 0.4, 0), unit="mm")
    result.label((0, 0, 0), "样块", (750, 400))
    assert result.ax.texts[0].get_text() == "0.5 mm"
    assert Image.open(result.save(tmp_path / "plot.png")).size == (480, 300)
    assert result.save(tmp_path / "plot.png").name == "plot_1.png"


def test_gallery():
    root = Path(__file__).resolve().parents[1] / "examples"
    for src in [*root.glob("rendering/*.py"), root / "drawing/mural_2d.py"]:
        assert f"{src.parent.name}/{src.name}" in (root / "gallery.html").read_text()
        with Image.open(root / "images" / (src.stem + ".png")) as image:
            image.verify()


@pytest.mark.skipif(os.getenv("PLOTFORGE_TEST_RENDER") != "1", reason="按需执行 Blender 测试")
@pytest.mark.parametrize("projection", ["ortho", "perspective"])
def test_worker(tmp_path, projection):
    # 四色纹理检查实际 UV 方向和相机变换，避免只比较两个共用同一错误的公式。
    pixels = np.zeros((80, 120, 3), np.uint8)
    pixels[:40, :60, 0] = pixels[:40, 60:, 1] = pixels[40:, :60, 2] = 255
    part = box((3, 2, 0.5), center=(0, 0, 0.25), top=Material(texture=Texture(pixels)))
    scene = Scene(
        camera=Camera(position=(-2, -4, 7), target=(0, 0, 0), projection=projection, scale=5),
        lights=(),
        ambient=1,
        floor=None,
    ).add(part)
    path = tmp_path / "test.blend"
    r = scene.render(size=(240, 160), samples=2, denoise=False, blend=path, threads=2)
    assert path.stat().st_size > 1000
    for index, xy in enumerate([(30, 20), (90, 20), (30, 60)]):
        x, y = r.project(part.pixel(*xy))
        pixel = r.frame.getpixel((int(x * 0.24), 159 - int(y * 0.24)))
        assert np.argmax(pixel[:3]) == index and pixel[index] > 120
    assert r.frame.getpixel((0, 0))[3] == 0
    with pytest.raises(FileExistsError):
        scene.render(blend=path)
