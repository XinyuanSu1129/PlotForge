"""覆盖目录、样例、字体、输出与绘图语义。"""

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.text as mtext
import numpy as np
import pandas as pd
import pytest
from PIL import Image
from plotforge import CATALOG, Axis, Canvas, Export, Frame, Marks, Plotter, Style, recommend, variables


def test_coverage():
    folder = Path(__file__).resolve().parents[1] / "examples"
    names = {n for n in dir(Plotter) if not n.startswith("_") and callable(getattr(Plotter, n))}
    assert names == set(recommend()) == {p.stem for p in folder.glob("*.py")}
    for n in names:
        with Image.open(folder / "images" / (n + ".png")) as im:
            assert im.width > 400 and im.height > 300
            im.verify()


def test_variable_roles():
    df = pd.DataFrame(dict(id=[3, 5], year=[2021, 2022], group=[1, 2], value=[4.0, 5.0]))
    roles = {"id": None, "year": "T", "group": "C"}
    assert variables(df, roles=roles) == {"year": "T", "group": "C", "value": "Q"}
    assert "plot_bubble_matrix" in recommend(df, roles=roles)
    assert recommend("CTQ") == recommend("QTC")
    assert recommend("QQ", structure="配对", purpose="一致性") == ("plot_bland_altman",)
    assert "plot_ternary" not in recommend(n=2)
    assert "pca_analysis" in recommend("QQQQQC")
    assert "plot_radar" not in recommend("CQQ")
    assert "plot_count" in recommend("C")
    assert "plot_contingency" in recommend("CC")
    assert all(item.method in recommend(n=item.minimum) for item in CATALOG)
    with pytest.raises(ValueError):
        recommend("XY")


def test_style_and_export(tmp_path):
    previous = plt.rcParams["font.family"].copy()
    style = Style(
        canvas=Canvas(gradient="mist", angle=45),
        x=Axis(step=1, minor=2),
        y=Axis(limits=(0, 8)),
        marks=Marks(notes=((1, 4, "峰值"),), xbands=((0.2, 0.4),)),
        frame=Frame(grid=False),
        export=Export(formats=("png", "svg", "pdf"), name="sample", dpi=90),
    )
    p = Plotter(style=style, show=False, save_path=tmp_path)
    fig = p.plot_errorbar([0, 1, 2], [2, 4, 3], yerr=0.2)
    assert len(p.saved_paths) == 3 and all(path.stat().st_size > 1000 for path in p.saved_paths)
    ax = fig.axes[0]
    assert ax.get_ylim() == (0, 8)
    assert sum(t.get_text() == "峰值" for t in ax.texts) == 1
    assert all(label.get_fontfamily() == p.family for label in fig.findobj(mtext.Text) if label.get_text())
    assert ax.xaxis.get_major_ticks()[0].get_tickdir() == "in"
    assert not any(g.get_visible() for g in ax.get_xgridlines())
    assert previous == plt.rcParams["font.family"]
    assert not plt.get_fignums()


def test_composition_and_errors():
    p = Plotter(show=False)
    f = p.plot_ternary([[1, 1, 1]])
    np.testing.assert_allclose(f.axes[0].collections[-1].get_offsets()[0], [0.5, np.sqrt(3) / 6])
    with pytest.raises(ValueError):
        p.plot_ternary([[0, 0, 0]])
    with pytest.raises(ValueError):
        p.plot_mean_ci([0, 1], [[2, 3]])
    assert not plt.get_fignums()


def test_counts():
    p = Plotter(show=False)
    f = p.plot_count(["b", "b", "a"], normalize=True)
    np.testing.assert_allclose([b.get_height() for b in f.axes[0].patches], [2 / 3, 1 / 3])
    f = p.plot_contingency(["a", "a", "b"], ["x", "y", "x"], normalize="index")
    np.testing.assert_allclose(f.axes[0].collections[0].get_array().reshape(2, 2), [[0.5, 0.5], [1, 0]])
