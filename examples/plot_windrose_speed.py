"""风速等级风玫瑰图。模拟某建筑周围的气流观测，方向为来向，静风计入分母。"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import plotforge as pf

rng = np.random.default_rng(72)
directions = np.rad2deg(rng.vonmises(np.deg2rad(225), 1.7, 420)) % 360
speed = rng.weibull(2.2, 420)*6.4
speed[:28] = 0.2
directions[:28] = np.nan
result = pf.plot(
    "windrose_speed", directions, speed, speed_bins=(2, 5, 8, 11), calm_threshold=.5,
    directions_count=16, speed_unit="m/s", cmap="viridis",
    config=pf.settings(preset="journal_inward", title="局地风向及风速等级 / 模拟数据",
                       canvas={"size": (7.6, 6.2)}, export={"dpi": 300}),
)
assert np.isclose(result.statistics["frequency_percent"].sum()+result.statistics["calm_percent"],100)

# Put the sample summary in the wind-speed legend rather than a detached footer.
ax = result.axes[0]
for artist in list(ax.texts):
    if artist.get_text().startswith("Calm:"):
        artist.remove()
legend = ax.get_legend()
legend_style = ax.title.get_fontproperties().copy()
legend_style.set_size(10)
legend.set_title(f"风速 (m/s)\n静风 {result.statistics['calm_percent']:.1f}% · n = {result.statistics['total_count']}",
                 prop=legend_style)

print(result.check_quality()["issues"])
print(result.save(here / "images" / (Path(__file__).stem + ".png")))
