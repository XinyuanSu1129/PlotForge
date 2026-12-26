"""独立面积图，适合带正负偏差的有序序列。"""

import numpy as np
from matplotlib import pyplot as plt
from ...core.base import PlotBase, drawing


class Area(PlotBase):
    @drawing
    def plot_area(
        self,
        x,
        y,
        *,
        baseline=0,
        positive="#317990",
        negative="#bd5945",
        alpha=0.4,
        linewidth=1.6,
        width_height=(8, 4.5),
        save_path=True,
        dpi=600,
    ):
        """填充曲线与基线之间的区域。交点按线性插值确定。"""
        y = np.asarray(y, dtype=float)
        fig, ax = plt.subplots(figsize=width_height)
        for mask, color in [(y >= baseline, positive), (y < baseline, negative)]:
            ax.fill_between(x, y, baseline, where=mask, interpolate=True, color=color, alpha=alpha)
        ax.plot(x, y, color=self.color_palette[0], lw=linewidth)
        ax.axhline(baseline, lw=0.8, color="#354658")
        self._save(save_path, "plot_area.png", dpi)
        self._finish()
        return fig
