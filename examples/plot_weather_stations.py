"""气象站填图。几何边界、站号及所有观测均为模拟数据。"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import plotforge as pf

# 平面坐标使用 km，x 向东，y 向北；温度与露点：°C；气压：hPa。
p=np.array([[0,0],[2.8,.4],[5.6,1.2],[1.2,2.5],[4.1,3.2],[7.3,3.7],[.3,5.1],[3.0,5.8],[6.2,5.5]])
temp=[14.5,15.0,16.6,13.2,14.1,17.2,12.6,13.1,15.5]
dew=[7.0,7.5,10.3,7.8,8.1,12.2,7.3,np.nan,9.6]
pressure=[1018.2,1018.4,1017.7,1019.4,1018.5,1017.2,1020.0,1019.5,1018.1]
result=pf.plot(
    "weather_stations",p,coordinate_system="cartesian",
    temperature=temp,dewpoint=dew,pressure=pressure,cloud_cover=[0,2,4,3,5,7,8,np.nan,6],
    u=[-3,2,3,-4,3,5,-3,-2,4],v=[4,2,3,-2,2,-1,4,3,-2],
    station_ids=[f"S{i+1:02d}" for i in range(len(p))],
    boundary=[(-1.4,-.9),(7.0,-.9),(8.8,2.4),(8.4,6.6),(-1.4,6.8)],point_area=65,barb_length=5.5,
    config=pf.settings(preset="journal_inward", title="局地气象站观测填图 / 模拟数据",
                       canvas={"size": (9.5, 7)}, x={"label": "东向距离 (km)"},
                       y={"label": "北向距离 (km)"}, font={"note": 11}, export={"dpi": 300}),
)

# Replace the dense explanation below the axes with a compact station key.
# All mapped values retain their conventional station quadrants and units.
ax = result.axes[0]
for artist in list(ax.texts):
    if artist.get_text().startswith("Upper left:"):
        artist.remove()
ax.text(1.035, .98, "站点符号\n左上 温度 (°C)\n左下 露点 (°C)\n右上 气压 (hPa)\n右下 站号\n圆形 云量 (0–8)\n风羽 5/10/50 kt",
        transform=ax.transAxes, ha="left", va="top", fontsize=10,
        fontfamily=ax.title.get_fontfamily(),
        bbox=dict(facecolor="white", edgecolor="#b0c2c3", alpha=.90, pad=5))
print(result.check_quality()["issues"])
print(result.save(here / "images" / (Path(__file__).stem + ".png")))
