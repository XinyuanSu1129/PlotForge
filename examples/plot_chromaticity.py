"""颜料 xy 色度位置比较（合成示例），底图取自 CIE 标准色度轨迹。"""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

# 模拟已完成标准测色流程的数据；并非古代壁画实测坐标。
x = [.57,.59,.54,.51,.49,.48,.31,.32,.30,.25,.23,.26]
y = [.33,.34,.36,.39,.38,.36,.54,.52,.51,.20,.23,.22]
groups = ["红色组"]*3+["黄色组"]*3+["绿色组"]*3+["蓝色组"]*3
cfg = pf.settings(preset=journal("CIE 1931 xy  ·  颜料测色"), canvas=dict(
    palette=("#ad3d30","#d1a230","#377e6a","#385e94")), frame=dict(grid=False))
r = pf.plot("chromaticity", x, y, groups=groups, white_point=(.3127,.3290),
            gamut=[[.64,.33],[.30,.60],[.15,.06]], point_area=70, config=cfg)
export(r, __file__)
