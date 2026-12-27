"""多阶段桑基图 · plot_sankey。模拟数据，每行记录同一条路径上的样品数。"""

import sys
from pathlib import Path

import pandas as pd

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "recipes"))
from regression_fit import pf, journal, export

# 将原有的色层与候选矿物计数按模拟检测结果拆分，每件样品只计一次。
flows = pd.DataFrame([
    ("红色", "赤铁矿", "已确认", 32),
    ("红色", "赤铁矿", "待复核", 6),
    ("红色", "朱砂", "已确认", 18),
    ("红色", "朱砂", "待复核", 6),
    ("黄色", "针铁矿", "已确认", 24),
    ("黄色", "针铁矿", "待复核", 8),
    ("黄色", "针铁矿", "证据不足", 3),
    ("黄色", "赤铁矿", "已确认", 6),
    ("绿色", "孔雀石", "已确认", 22),
    ("绿色", "孔雀石", "待复核", 9),
    ("绿色", "蓝铜矿", "待复核", 5),
    ("绿色", "蓝铜矿", "证据不足", 3),
    ("蓝色", "蓝铜矿", "已确认", 17),
    ("蓝色", "蓝铜矿", "待复核", 7),
    ("蓝色", "蓝铜矿", "证据不足", 3),
    ("蓝色", "群青", "已确认", 11),
    ("蓝色", "群青", "证据不足", 4),
], columns=["色层", "候选矿物", "检测结果", "样品数"])

result = pf.plot(
    "sankey", data=flows, source="色层", via="候选矿物", target="检测结果", values="样品数",
    gap=.046, node_width=.025, alpha=.58, show_values=True, figure_size=(12, 5.3),
    config=pf.settings(preset=journal("色层、候选矿物与检测结果  ·  样品数"),
                       canvas=dict(palette=("#bd5343", "#d69b32", "#268e79", "#376ea7"))),
)
export(result, __file__)
