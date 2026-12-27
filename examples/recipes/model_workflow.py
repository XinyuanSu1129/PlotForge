"""模型完整绘图工作流：查找、参数协议、预检、绘图、验图、修复、导出。"""

from pathlib import Path
import sys
import json

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf
import numpy as np

out = here.parent / "images" / (Path(__file__).stem + ".png")
# 仅为演示的合成数据。每行观测为一对 x、y。模型按需读单方法卡。
name = pf.search("年度变化趋势", variables="TQ", kind="plot")[0]
contract = pf.schema(name, compact=True)
print("selected:", name, json.dumps(contract["data_shapes"], ensure_ascii=False))
x = np.arange(2018, 2025)
y = [12, 18, 15, 23, 27, 25, 32]
cfg = pf.settings(
    preset="publication",
    canvas={"size": (7, 4)},
    x={"label": "Year", "ticks": tuple(x), "limits": (2017.4, 2024.6)},
    y={"label": "Count", "limits": (0, 40)},
    frame={"direction": "in", "grid": False},
)
style = {"line_color": "#487c87", "line_width": 2, "marker": "o", "marker_size": 5}
assert pf.validate(name, x, y, config=cfg, style=style)
r = pf.plot(name, x, y, config=cfg, style=style)
# 故意让两条标注重叠，然后通过质检诊断定位。只移动注释，不改变观测值。
low, high = np.argmin(y), np.argmax(y)
anchor = (x[low], y[low] + 4)
r.add_text(anchor, f"Min {y[low]}", name="minimum", font_size=11, ha="center")
r.add_text(anchor, f"Max {y[high]}", name="peak", font_size=11, ha="center")
first = r.check_quality()
assert any(i["code"] == "text_overlap" for i in first["issues"])
r.move("peak", dx=x[high] - x[low], dy=y[high] - y[low], unit="data")
final = r.check_quality()
print("before:", first["counts"], "after:", final["counts"])
assert final["ok"], final["issues"]
print(r.save(out, dpi=230))
