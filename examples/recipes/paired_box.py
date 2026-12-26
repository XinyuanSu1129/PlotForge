"""配对箱线图与个体轨迹。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

import pandas as pd

rng = np.random.default_rng(91)
before = rng.normal(12, 1.8, 22)
after = before + rng.normal(-2.7, 1.85, len(before))
frame = pd.DataFrame({"处理前": before, "处理后": after})
result = pf.plot("box", data=frame, widths=.34, colors=["#98cdc9", "#f2bc94"],
                 config=journal("同一试件的处理前后变化", "阶段", "吸水率（%）"))
result.figure.set_layout_engine('constrained')
ax = result.axes[0]
for a, b in zip(before, after):
    ax.plot([1.2, 1.8], [a, b], marker="o", ms=4, lw=1.1, alpha=.72,
            color="#257884" if b < a else "#c45732")
export(result, __file__)
