"""多孔材料三维体素（示意掩码，不是显微 CT 实测或形貌重建）。"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import plotforge as pf

i,j,k=np.indices((11,10,9))
occupied=(i-5)**2/24+(j-4.5)**2/19+(k-4)**2/14<1
# 仅为示意：贯通孔与内部不规则空穴。
occupied &= ((i-4.7)**2+(j-4.0)**2>3.2)
occupied &= (((i-7.4)**2+(j-6.7)**2+(k-4)**2)>3.5)
values=.6+.12*k+.05*i
result=pf.plot(
    "voxels",occupied,spacing=(.3,.3,.3),values=values,cmap="YlOrBr",
    edge_color="#89552a95",line_width=.35,elevation=26,azimuth=-52,
    colorbar_label="模拟属性值 (a.u.)",z_label="z (mm)",
    config=pf.settings(preset="journal_inward",title="多孔体素模型 / 模拟数据",
                       canvas={"size":(7.5,6.3)},x={"label":"x (mm)"},y={"label":"y (mm)"},
                       export={"dpi":300}),
)
assert np.isclose(result.statistics["physical_volume"],occupied.sum()*.3**3)

print(result.check_quality()["issues"])
print(result.save(here / "images" / (Path(__file__).stem + ".png")))
