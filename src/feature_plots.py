"""Training-only feature diagnostics and descriptive partition audits."""
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap

from .plots import BLUE, RED, TEAL, AMBER, INK, SOFT, PANEL, canvas, save


def draw(d, parts, stats):
    symbol = d.symbol.iat[0]
    x = parts["train"][stats["features"]]
    note = f"Training partition only   /   {len(x):,} observations   /   {len(x.columns)} trailing predictors"
    fig, ax = canvas(d, "Feature correlations", note, size=(11, 10))
    fig.subplots_adjust(bottom=.22, left=.21, right=.97)
    cmap = LinearSegmentedColormap.from_list("diverging", [RED, "#142941", TEAL])
    sns.heatmap(x.corr(), vmin=-1, vmax=1, center=0, cmap=cmap, square=True,
                linewidths=.6, linecolor=PANEL, ax=ax, cbar_kws={"shrink": .8})
    ax.set_xticklabels(ax.get_xticklabels(), rotation=55, ha="right")
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    save(fig, symbol, "correlation")

    fig, axes = canvas(d, "Feature distributions", note, rows=6, cols=3, size=(12, 13))
    fig.subplots_adjust(bottom=.075, hspace=.85)
    for col, ax in zip(x, axes.flat):
        ax.hist(x[col], bins=min(24, max(5, int(np.sqrt(len(x))))), color=BLUE, edgecolor=PANEL)
        ax.set_title(col, loc="left", size=11, weight="bold")
        ax.locator_params(axis="x", nbins=4)
        ax.tick_params(labelsize=8)
    save(fig, symbol, "distributions")

    fig, ax = canvas(d, "Next-session direction", "Counts after boundary purging   /   Direction follows the official close.")
    for i, (k, label, color) in enumerate([(-1, "Down", RED), (0, "Unchanged", AMBER), (1, "Up", TEAL)]):
        counts = [p.target_direction.eq(k).sum() for p in parts.values()]
        bars = ax.bar(np.arange(3)+(i-1)*.23, counts, width=.21, color=color, label=label)
        ax.bar_label(bars, padding=4, color=INK)
    ax.set_xticks(range(3), [key.title() for key in parts])
    ax.set_ylim(0, ax.get_ylim()[1]*1.3)
    ax.legend(loc="upper right", ncol=3, frameon=False)
    ax.set_ylabel("Samples")
    save(fig, symbol, "classes")

    fig, ax = canvas(d, "Chronological partitions",
                     "Sample dates and counts   /   White ticks mark purged observations. Gray spans show warm-up and inference.")
    # Use session indices so a long calendar gap cannot suggest additional observations.
    ax.set_axis_off()
    pos = dict(zip(d.date, range(len(d))))
    ax.set_xlim(0, len(d))
    ax.set_ylim(0, 1)
    ax.barh(.78, len(d), height=.16, color="#3a526a")
    for row, ((key, p), color) in enumerate(zip(parts.items(), [TEAL, AMBER, BLUE])):
        ax.barh(.78, len(p), left=pos[p.date.iat[0]], height=.16, color=color)
        y = .49 - .18*row
        ax.text(.03, y, key.title(), color=color, weight="bold", transform=ax.transAxes, size=13)
        ax.text(.31, y, f"{len(p):,} samples", transform=ax.transAxes, color=SOFT, size=12)
        ax.text(.56, y, f"{p.date.iat[0]:%d %b %Y}   —   {p.date.iat[-1]:%d %b %Y}",
                transform=ax.transAxes, size=12)
    for date in stats["purged"]:
        ax.vlines(pos[pd.Timestamp(date)]+.5, .66, .90, color=INK, lw=1.5)
    save(fig, symbol, "partitions")
