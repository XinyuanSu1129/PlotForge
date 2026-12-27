"""Harris 地层关系：年轻地层在上、早期地层在下。考古记录为模拟数据。"""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

younger = ["101","102","103","104","104","105","106","107","107","108","101"]
older =   ["102","103","105","105","106","108","108","109","108","109","109"]
nodes = ["101","102","103","104","105","106","107","108","109"]
groups = {"101":"表层堆积","102":"上部活动层","103":"上部活动层","104":"上部活动层",
          "105":"下部活动层","106":"下部活动层","107":"下部活动层","108":"原始地层","109":"原始地层"}
cfg = pf.settings(preset=journal("叠压记录的 Harris 矩阵"), canvas=dict(
    palette=("#b96a51","#507d8f","#698e74","#7c8190")), frame=dict(grid=False))
r = pf.plot("harris", younger, older, nodes=nodes, node_groups=groups, arrows=True,
            node_width=.88, node_height=.42, line_width=1.5, config=cfg)
export(r, __file__)
