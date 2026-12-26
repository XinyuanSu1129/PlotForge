"""两期同组观测的斜率图。"""

import matplotlib.pyplot as plt
from ...core.base import PlotBase, drawing
from ...data.validation import columns


class Slope(PlotBase):
    @drawing
    def plot_slope(
        self,
        labels,
        before,
        after,
        *,
        stages=("前", "后"),
        increase="#206e7a",
        decrease="#ac4638",
        marker="o",
        linewidth=1.8,
        fmt="{:g}",
        width_height=(7, 4.5),
        save_path=True,
        dpi=600,
    ):
        """每行一对数值，左右对齐两期。按增减方向着色。"""
        columns("plot_slope", labels=labels, before=before, after=after)
        if len(stages) != 2:
            raise ValueError("stages 应有两个阶段")
        fig, ax = plt.subplots(figsize=width_height)
        for label, a, b in zip(labels, before, after):
            color = increase if b >= a else decrease
            ax.plot([0, 1], [a, b], color=color, lw=linewidth, marker=marker)
            ax.text(
                -0.03,
                a,
                f"{label}   {fmt.format(a)}",
                ha="right",
                va="center",
                color=color,
                fontsize=self.style.font.note,
            )
            ax.text(1.03, b, fmt.format(b), ha="left", va="center", color=color, fontsize=self.style.font.note)
        ax.set_xticks([0, 1], stages)
        ax.set_xlim(-0.34, 1.25)
        ax.margins(y=0.15)
        self._save(save_path, "plot_slope.png", dpi)
        self._finish()
        return fig
