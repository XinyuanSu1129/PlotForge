"""第二版回归检查，覆盖数据、标注、矢量组件与像素参考。"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import pytest
from PIL import Image
from plotforge import Drawing, Plotter, Style, Axis, Figure, theme, recommend, describe, Layer
from plotforge.annotations import Circle, Text, Angle, Arrow, Bracket, Rectangle, Connector
from plotforge.drawing import block, section
from plotforge.data import grouped, grid, repeated

root = Path(__file__).resolve().parents[1]


def test_catalog():
    index = json.loads((root / "catalog.json").read_text())
    assert set(index) == set(recommend())
    for k in index:
        d = describe(k)
        assert d["signature"] == index[k]["signature"]
        assert (root / d["source"]).exists()
    assert recommend(variables="QQ", geometry="线", capabilities=["局部放大"]) == ("plot_inset",)
    assert "plot_regression" in recommend("QQ", geometry="线", capabilities="置信区间")
    assert recommend("QQ", geometry="线", capabilities="三维") == ()


@pytest.mark.parametrize(
    "name",
    ["thesis", "presentation", "minimal", "journal", "single_column", "double_column", "grayscale", "transparent"],
)
def test_themes(name):
    r = Plotter(result="unified", show=False, style=theme(name)).plot_area([0, 1, 2], [2, -1, 3])
    assert len(r.axes) == 1 and r.figure and r.artists


def test_data(tmp_path):
    df = pd.DataFrame(dict(t=[1, 2, 3], v=[3, 5, 4]))
    p = Plotter(show=False, result="unified")
    for method in [p.plot_scatter, p.plot_line, p.plot_step]:
        r = method(data=df, x="t", y="v")
        assert len(r.axes) == 1
        r.annotate(Circle((2, 5), 6, mode="points"))
        assert r.save(tmp_path / "a.png", dpi=72).exists()
    assert len(list(tmp_path.glob("*.png"))) == 3
    with pytest.raises(ValueError, match="长度"):
        p.plot_scatter(x=[1, 2], y=[3])
    with pytest.raises(ValueError, match="缺失"):
        p.plot_line([1, 2], [np.nan, 1])
    with pytest.raises(TypeError, match="相近"):
        p.plot_line([1, 2], [1, 3], line_widh=2)
    with pytest.raises(ValueError, match="正值"):
        Plotter(style=Style(x=Axis(scale="log"))).plot_step([0, 1], [1, 2])
    with pytest.raises(ValueError):
        p.plot_grouped_bar(["a"], [[1, 2]])
    assert len(p.plot_line(data={"A": df, "B": df}, show_in_one=False).figures) == 2


def test_export_metadata(tmp_path):
    result = Plotter(show=False, result="unified").plot_step([0, 1], [1, 2])
    credits = "数据来源 · © Example"
    path = result.save(tmp_path / "figure.png", dpi=72, metadata={"Description": credits})
    with Image.open(path) as image:
        assert image.info["Description"] == credits


def test_tables():
    df = pd.DataFrame(dict(x=[1, 2, 1, 2], y=[1, 1, 2, 2], v=[1, 3, 2, 4]))
    assert grid(df, "x", "y", "v")[2].tolist() == [[1, 3], [2, 4]]
    assert grouped(df, "x", "v")[1].tolist() == [1, 2]
    assert repeated(df, "x", ["y", "v"])[1].shape == (2, 4)
    with pytest.raises(ValueError):
        grid(df.iloc[:3], "x", "y", "v")


def test_mark_export(tmp_path):
    s = Style(
        annotations=(
            Text((0.2, 0.8), "峰值", coordinates="axes"),
            Bracket((0, 1), (1, 1), "a"),
            Circle((0, 1), 7, mode="points"),
        )
    )
    p = Plotter(show=False, style=s, result="unified", save_path=tmp_path)
    r = p.plot_step([0, 1], [1, 2], dpi=80)
    assert len(r.saved_paths) == 1 and sum(x.get_text() == "峰值" for x in r.axes[0].texts) == 1
    f = Figure(cols=2)
    f.add(Connector((0, 0), (1, 1)), Angle((0.2, 0.2), 0.1, 0, 45, panel=1))
    assert f.save(tmp_path / "test.svg").stat().st_size > 1000
    f.close()


def test_group_and_export(tmp_path):
    d = Drawing(300, 200)
    with d.group("a", origin=(45, 22)):
        section(d, (0, 0), [Layer("test", 30, "#554938", "brick")], length=100)
        block(d, (90, 30), [Layer("sand", 13, "#ab9765", "grain")], width=98, depth=40)
    d.visible("a", False)
    assert all(not a.get_visible() for a in d.groups["a"])
    d.visible("a")
    path = d.save(tmp_path / "a.svg")
    assert "<image" not in path.read_text()
    assert b"%PDF" in d.save(tmp_path / "a.pdf").read_bytes()


@pytest.mark.parametrize(
    "name", ["section", "process", "blocks", "freeform", "marks", "layers", "plot_slope", "plot_area"]
)
def test_image_reference(name, tmp_path):
    # Compare a fresh export to bundled references. 同尺寸缩略后比较，容忍抗锯齿差异。
    src = next((root / "examples").rglob(name + ".py"))
    code = (
        src.read_text()
        .replace('here.parent / "images"', 'here / "images"')
        .replace('here.parent/"images"', 'here/"images"')
    )
    exec(compile(code, str(src), "exec"), {"__file__": str(tmp_path / src.name), "__name__": "__main__"})

    def pixels(path):
        a = Image.open(path).convert("RGBA")
        return np.asarray(a.resize((360, 180)), float)

    assert (
        np.abs(
            pixels(tmp_path / "images" / (name + ".png")) - pixels(root / "examples/images" / (name + ".png"))
        ).mean()
        < 3
    )


@pytest.mark.parametrize("name", ["plot_line", "plot_scatter"])
def test_multimark(name):
    p = Plotter(result="unified", show=False)
    r = getattr(p, name)([1, 2, 3], [2, 4, 3], target_index=[0, 2], annotate_text=["A", "B"])
    assert [t.get_text() for t in r.axes[0].texts] == ["A", "B"]
    with pytest.raises(ValueError, match="数量"):
        getattr(p, name)([1, 2], [2, 3], target_index=[0, 1], annotate_text=["A"])
