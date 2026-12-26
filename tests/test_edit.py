"""轻量调用、跨坐标编辑、版面尺寸及图像定位回归测试。"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image
import pytest
import matplotlib.pyplot as plt
import plotforge as pf
from plotforge.annotations.geometry import transform


def test_lookup():
    assert "plot_heatmap" in pf.search(variables="M")
    assert "image_comparison" in pf.search(variables="I")
    assert "mural_3d" in pf.search(variables="S")
    assert pf.search("折线图", variables=["X", "Y"])[0] == "plot_line"
    assert pf.search("带误差带的多组折线图")[0] == "error_band"
    assert "custom_legend" in pf.parameters("bars")["options"]
    assert pf.describe("line")["method"] == "plot_line"
    assert pf.defaults("line")["config"]["frame"]["direction"] == "in"
    assert pf.example_paths("line")["example"].exists()
    with pytest.raises(KeyError):
        pf.describe("linee")
    assert not plt.get_fignums()


def test_preflight():
    with pytest.raises(ValueError):
        pf.validate("line", [1], [1, 2])
    with pytest.raises(TypeError, match="linewidth"):
        pf.validate("line", [1], [2], style=dict(linewdith=3))
    with pytest.raises(TypeError, match="limits"):
        pf.settings(x=dict(limts=(0, 1)))
    with pytest.raises(ValueError):
        pf.settings(canvas=dict(gradient="oops"))
    with pytest.raises(ValueError):
        pf.settings(x=dict(step=1, ticks=[1, 2]))
    with pytest.raises(ValueError):
        pf.validate("bars")
    df = pd.DataFrame(dict(x=[1, 2, 3], y=[3, 5, 4]))
    assert pf.validate("correlation", df, method="spearman")
    assert pf.validate("scatter", data=df, x="x", y="y")
    assert not plt.get_fignums()


def test_edit(tmp_path):
    old = pf.use_style("publication")
    try:
        r = pf.line([0, 1, 2], [1, 3, 1], style={"color": "red"})
        r.register("a", r.axes[0].lines[0])
        np.testing.assert_allclose(r.crossings("a", 2), [[0.5, 2], [1.5, 2]])
        r.add_text(text="A", anchor="a.max", name="text")
        assert r.elements["text"].get_position() == (1, 3)
        c = r.add_circle((1, 2), 0.1, name="c")
        r.update("c", radius=0.25)
        r.move("c", dx=0.3)
        np.testing.assert_allclose(c.get_transform().transform((0, 0)), r.axes[0].transData.transform((1.3, 2)))
        r.remove("text")
        assert "text" not in r.elements
        r.set_background("mist")
        r.set_background("auto")
        assert sum(a.get_gid() == "plotforge_background" for a in r.axes[0].artists) == 1
        r.add_inset((0.5, 1.2), (1.6, 3.1))
        assert r.preview(dpi=65).width > 200
        assert r.save(tmp_path / "edit.svg").exists()
    finally:
        pf.use_style(old)


def test_group_and_photo(tmp_path):
    d = pf.Drawing(400, 300)
    im = Image.new("RGB", (60, 50), "blue")
    p = pf.Photo(im).crop((0, 0, 5, 4), units="mm", dpi=254).mask()
    assert p.image.size == (50, 40)
    assert p.image.getpixel((0, 0))[-1] == 0
    assert im.mode == "RGB"
    p.save_history(tmp_path / "ops.json")
    with pytest.raises(FileExistsError):
        p.save_history(tmp_path / "ops.json")
    with d.group("g", origin=(50, 60)):
        layer = d.image(im, 0, 0, 60, 50)
    d.transform_group("g", dx=60, dy=12, angle=90)
    np.testing.assert_allclose(layer.point(0, 50), (110, 72))
    np.testing.assert_allclose(layer.pixel(*layer.point(17, 35)), (17, 35))
    assert d.preview().getpixel((85, 198))[:3] == (0, 0, 255)


def test_layout(tmp_path):
    f = pf.Layout(2, 2, width=200, height=100, margin=10, gap=(12, 9))
    try:
        a = f.panel(0, 0)
        b = f.panel(0, 1)
        f.panel(1, 0, colspan=2)
        with pytest.raises(ValueError):
            f.panel(0, 0)
        assert (b.get_position().x0 - a.get_position().x1) * 200 == pytest.approx(12)
        np.testing.assert_allclose(transform(a, "mm").transform((25.4, 25.4)), [f.figure.dpi] * 2)
        f.label_all()
        path = f.save(tmp_path / "layout.png", dpi=127)
        with Image.open(path) as im:
            assert im.size == (1000, 500)
    finally:
        f.close()


def test_all_paths():
    root = Path(__file__).resolve().parents[1]
    items = json.loads((root / "catalog/index.json").read_text())
    scripts = {p.stem for p in (root / "examples").rglob("*.py")}
    assert set(items) == scripts
    html = (root / "examples/gallery.html").read_text()
    for name, d in items.items():
        assert d["example"].removeprefix("examples/") in html
        assert (root / d["preview"]).exists()
