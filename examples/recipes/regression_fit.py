"""回归拟合图与独立测试集评价。模拟壁画颜料老化，其他四张模型解释图共用本脚本。"""

import sys
from pathlib import Path
from itertools import combinations

import matplotlib
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_squared_error

matplotlib.use("Agg")
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf

names = ["湿度", "光照", "温度", "盐分", "粒径", "厚度"]
limits = np.array([[30, 90], [50, 850], [10, 40], [0, 4], [2, 30], [15, 90]])


def experiment():
    """标准化自变量独立服从 U(-1,1)，总体均值为零。仅适用于此处的线性加二阶交叉项模型。"""
    rng = np.random.default_rng(368)
    z = rng.uniform(-1, 1, (1600, len(names)))
    pairs = list(combinations(range(len(names)), 2))
    design = np.column_stack([z] + [z[:, i] * z[:, j] for i, j in pairs])
    response = 15 + z @ [3.8, 2.7, 1.6, 1.2, -.7, -.35] + rng.normal(0, .94, len(z))
    for i, j, weight in [(0, 1, 3.9), (0, 3, 2.4), (1, 2, 1.85), (2, 4, -1.3), (3, 5, .8)]:
        response += weight * z[:, i] * z[:, j]
    model = LinearRegression().fit(design[:1200], response[:1200])
    test = design[1200:]
    pred = model.predict(test)
    # 独立零均值背景下，缺任一成员的乘积项期望为零，故二元项对半分摊。
    n = len(names)
    terms = test * model.coef_
    interactions = np.zeros((len(test), n, n))
    for j in range(n):
        interactions[:, j, j] = terms[:, j]
    for k, (i, j) in enumerate(pairs, start=n):
        interactions[:, i, j] = interactions[:, j, i] = terms[:, k] / 2
    contributions = interactions.sum(axis=2)
    np.testing.assert_allclose(model.intercept_ + contributions.sum(axis=1), pred)
    features = limits.mean(axis=1) + test[:, :n] * np.ptp(limits, axis=1) / 2
    return features, contributions, interactions, response[1200:], pred, model


def journal(title, xlabel="", ylabel=""):
    return pf.settings(
        title=title + "   /   模拟数据",
        canvas=dict(gradient=None, palette=("#197b88", "#c15937", "#74619a", "#d49a39")),
        x=dict(label=xlabel or None), y=dict(label=ylabel or None),
        frame=dict(direction="out", top=False, right=False, grid_alpha=.18, grid_axis="y",
                   border=.75, color="#658493", length=3),
        font=dict(title=15, label=12, tick=11, note=10, color="#18374b", weight="normal"),
        legend=dict(frame=False), export=dict(dpi=300),
    )


def export(result, script):
    print(result.check_quality()["issues"])
    print(result.save(here.parent / "images" / (Path(script).stem + ".png")))


if __name__ == "__main__":
    _, _, _, observed, predicted, _ = experiment()
    result = pf.plot(
        "regression", x=observed, y=predicted,
        config=journal("颜料老化  ·  测试集拟合", "模拟观测色差 ΔE", "预测色差 ΔE"),
        confidence_level=.95, bootstrap=500, seed=26, point_area=27,
        alpha=.58, line_color="#c15937", figure_size=(7.6, 5.6),
    )
    ax = result.axes[0]
    ax.plot([5, 29], [5, 29], ls="--", color="#536d81", lw=1.2, label="1 ∶ 1")
    ax.set(xlim=(5, 29), ylim=(5, 29))
    rmse = mean_squared_error(observed, predicted) ** .5
    ax.text(.05, .92, f"n = {len(observed)}    R² = {r2_score(observed, predicted):.3f}    RMSE = {rmse:.2f}",
            transform=ax.transAxes, color="#18374b", fontproperties=ax.title.get_fontproperties())
    ax.legend(loc="lower right", frameon=False)
    export(result, __file__)

    # 加 --all 时一次生成五张图，每张图仍可单独运行。
    if "--all" in sys.argv:
        import runpy

        sys.path.insert(0, str(here))
        for path in (here.parent / "plot_shap_summary.py", here.parent / "plot_interaction_matrix.py",
                     here.parent / "plot_dependence.py", here / "interaction_surface.py"):
            runpy.run_path(str(path), run_name="__main__")
