import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from PIL import Image
from plotforge import Plotter


def linear(x, a, b):
    return a * x + b


x = np.arange(1.0, 21.0)
xy = pd.DataFrame({"x": x, "y": x + np.sin(x)})
groups = xy.assign(category=["A", "B"] * 10)
wide = pd.DataFrame(
    [[1.0, 2.0, 4.0, 8.0, 9.0], [2.0, 4.0, 5.0, 7.0, 10.0], [2.0, 3.0, 4.0, 6.0, 8.0]], columns=[1, 2, 3, 4, 5]
)
cases = {
    "plot_line": (xy, dict(max_show=True, fill_area=True)),
    "plot_scatter": (xy, dict(show_in_one=True)),
    "plot_function": (None, dict(function=np.sin, x_range=(0, 6))),
    "plot_box": (xy, {}),
    "plot_violin": (xy, {}),
    "plot_bars": (wide, {}),
    "plot_pie": (wide.iloc[:1], dict(labels=list("ABCDE"))),
    "plot_scatter_category": (groups, {}),
    "plot_scatter_mark_index": (groups.assign(id=x), dict(index="id", width_height=(6, 5))),
    "plot_heatmap": (wide, {}),
    "plot_2d_histogram": (xy, {}),
    "plot_qq": (xy, {}),
    "plot_distribution": (xy[["y"]], {}),
    "plot_jointdistribution": (groups, {}),
    "plot_ridge": (groups[["y", "category"]], {}),
    "peak_deconvolution": (xy, dict(deconvolution=[10], area=[15], high=[7])),
    "get_peak": (xy, {}),
    "get_plateau": (xy, {}),
    "find_data_peaks": (xy, {}),
    "pca_analysis": (groups, {}),
    "pca_loadings": (groups, {}),
    "dendrogram_clustering": (groups, {}),
    "agglomerative_clustering": (groups, {}),
    "polynomial_fitting": (xy, {}),
    "univariate_fitting": (xy, dict(function_model=linear)),
    "fitting_functional_after_fetching": (wide, dict(function_model=linear)),
    "fitting_multiple_functional_after_fetching": (wide, dict(function_model=linear)),
    "fitting_multiple_functional": (wide, dict(function_model=linear)),
    "fitting_multiple_according_model": (wide, {}),
    "plot_confusion": (None, dict(y_true=[0, 1, 1], y_pred=[0, 0, 1])),
    "plot_roc_curve": (None, dict(y_true=[0, 1, 1], y_score=[0.1, 0.9, 0.7])),
    "get_point_normal": (None, dict(mean=0, std=1, number=100)),
    "calculate_std": (None, dict(interval_symmetric=(-1, 1), probability=0.95)),
    "calculate_probability": (None, dict(mean=0, std=1, interval=(-1, 1))),
}


@pytest.mark.parametrize("name", cases)
def test_render(name):
    data, kwargs = cases[name]
    p = Plotter(data_df=data, show=False)
    getattr(p, name)(**kwargs)
    assert p.last_figure.axes
    p.last_figure.canvas.draw()
    assert not plt.get_fignums()


def test_save(tmp_path):
    p = Plotter(x_list=[1, 2], y_list=[3, 5], title="demo", save_path=tmp_path, show=False)
    p.plot_line(dpi=60)
    p.plot_line(dpi=60)
    assert [i.name for i in p.saved_paths] == ["demo.png", "demo_1.png"]
    for path in p.saved_paths:
        with Image.open(path) as im:
            im.verify()
    p.find_most_color_pixel(p.saved_paths[0])
    assert p.last_figure.axes


def test_map(tmp_path):
    rio = pytest.importorskip("rasterio")
    path = tmp_path / "sample.tif"
    with rio.open(
        path,
        "w",
        driver="GTiff",
        width=40,
        height=20,
        count=3,
        dtype="uint8",
        crs="EPSG:4326",
        transform=rio.transform.from_bounds(90, 25, 110, 35, 40, 20),
    ) as ds:
        ds.write(np.full((3, 20, 40), 127, dtype="uint8"))
    p = Plotter(show=False)
    p.plot_map(map_tif=path, lon_range=(90, 110), lat_range=(25, 35), map_width=5, reinforce_rivers=False)
    assert p.last_figure.axes[0].images


@pytest.mark.parametrize("model", ["line", "ridge", "lasso", "elastic", "vector", "tree", "forest"])
def test_models(model):
    p = Plotter(wide, show=False)
    p.fitting_multiple_according_model(fitting_method=model)
    assert p.last_figure.axes[0].lines


def test_multi_series(tmp_path):
    p = Plotter({"A": xy, "B": xy * 2}, show=False, save_path=tmp_path)
    p.plot_line(show_in_one=True, show_label=True, line_color="#008080", dpi=60)
    assert len(p.last_figure.axes[0].lines) == 2
    p.plot_scatter(point_color="navy", x_label="Time", max_show=True, dpi=60)
    assert len(p.saved_paths) == 3
    pd.testing.assert_frame_equal(p.data_dic["A"], xy)


def test_metrics():
    p = Plotter(show=False)
    assert p.plot_roc_curve([1, 2, 3], np.eye(3)) == {1: 1, 2: 1, 3: 1}
    assert p.plot_confusion([0, 1, 1], [0, 0, 1]).tolist() == [[1, 0], [1, 1]]
