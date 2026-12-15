"""Static, presentation-sized diagnostics for a single instrument."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
import numpy as np
import pandas as pd

from .data_loader import ROOT

FIGURES = ROOT / "results/figures"
BG, PANEL, INK, SOFT = "#091522", "#102237", "#eff6ff", "#adc3dc"
TEAL, AMBER, BLUE, RED = "#43e3be", "#ffc268", "#70b4ff", "#ff818a"
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": PANEL,
                     "axes.edgecolor": PANEL, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": SOFT, "font.size": 10,
                     "axes.axisbelow": True, "grid.color": "#23394f", "font.family": "DejaVu Sans"})


def canvas(d, title, note, rows=1, cols=1, size=(11, 5.5)):
    fig, axes = plt.subplots(rows, cols, figsize=size)
    fig.subplots_adjust(left=.095, right=.965, bottom=.14, top=1-1.42/size[1], hspace=.65, wspace=.28)
    symbol = d.symbol.iat[0]
    fig.text(.055, 1-.34/size[1], "BOURSE CHAND    /    RESEARCH", color=TEAL, weight="bold", size=9)
    fig.text(.945, 1-.39/size[1], symbol, ha="right", size=15, weight="bold")
    fig.text(.055, 1-.8/size[1], title, weight="bold", size=21)
    fig.text(.055, 1-1.12/size[1], note, color=SOFT)
    fig.text(.055, .025, f"TSETMC   /   {d.date.min():%d %b %Y} – {d.date.max():%d %b %Y}"
             if d.attrs.get("provider", "TSETMC") == "TSETMC" else "CSV import", color=SOFT, size=8)
    for ax in np.ravel(axes):
        ax.grid(axis="y")
        ax.tick_params(length=0, pad=6, labelsize=9)
    return fig, axes


def save(fig, symbol, name):
    folder = FIGURES / symbol
    folder.mkdir(exist_ok=True, parents=True)
    fig.savefig(folder / (name + ".png"), dpi=300)
    plt.close(fig)


def eda_plots(d, audit):
    symbol = d.symbol.iat[0]
    ret = d.close.pct_change(fill_method=None)
    split = d.date.diff().dt.days.gt(7).cumsum()
    for name, title, note, series, color in [
        ("price", "Official closing price", "Raw IRR   /   Amber markers show reference breaks. Lines stop at gaps over seven days.", d.close, TEAL),
        ("volatility", "Rolling volatility", "Sample standard deviation of the last 20 session returns   /   No annualization", ret.rolling(20).std(), AMBER),
        ("volume", "Daily trading volume", "Millions of shares   /   Each bar represents a session with trades.", d.volume / 1e6, BLUE)
    ]:
        fig, ax = canvas(d, title, note)
        if name == "volume":
            ax.bar(d.date, series, width=1 if len(d) < 150 else 1.6, color=color)
        else:
            for _, group in d.groupby(split):
                ax.plot(group.date, series.loc[group.index], color=color, lw=1.6)
            if name == "price":
                event = d.date.isin(pd.to_datetime(audit["reference_breaks"]))
                ax.scatter(d.date[event], d.close[event], color=AMBER, s=22, zorder=4)
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=1) if name == "volatility"
                                     else StrMethodFormatter("{x:,.0f}"))
        ax.margins(x=.02)
        save(fig, symbol, name)

    fig, ax = canvas(d, "Session return distribution",
                     "Simple official close-to-close return   /   Includes gaps and possible corporate actions")
    ax.hist(ret.dropna(), bins=max(15, int(np.sqrt(len(d))*2)), color=TEAL, edgecolor=PANEL)
    ax.axvline(0, color=AMBER, lw=1.1)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_ylabel("Sessions")
    save(fig, symbol, "returns")

    fig, ax = canvas(d, "Missing fields before cleaning",
                     f"{audit['dimensions'][0]:,} bounded records   /   Numeric zeros count as present. Trading activity is checked separately.")
    missing = pd.Series(audit["missing"])
    ax.set_axis_off()
    for i, (field, n) in enumerate(missing.items()):
        x, y = (i % 4) * .25, .79 - (i // 4) * .32
        ax.text(x, y+.10, field.upper(), color=SOFT, size=10, transform=ax.transAxes)
        ax.text(x, y-.04, f"{n:,} missing", color=AMBER if n else TEAL,
                weight="bold", size=14, transform=ax.transAxes)
    save(fig, symbol, "missing")

    fig, ax = canvas(d, "Price and volume summary",
                     f"{len(d):,} traded sessions   /   Raw official close in IRR and daily share volume")
    ax.set_axis_off()
    rows = [[label, *[f"{audit['statistics'][k][col]:,.1f}" for k in ("close", "volume")]]
            for label, col in zip(["Minimum", "25th percentile", "Median", "Mean", "75th percentile",
                                    "Maximum", "Standard deviation"], ["min", "25%", "50%", "mean", "75%", "max", "std"])]
    table = ax.table(cellText=rows, colLabels=["Statistic", "Close (IRR)", "Volume (shares)"],
                     colLoc="right", cellLoc="right", bbox=[0, 0, 1, 1])
    for (r, c), cell in table.get_celld().items():
        cell.set_facecolor(PANEL if r % 2 else "#162e44")
        cell.set_edgecolor(BG)
        cell.get_text().set_color(INK if r else TEAL)
        if c == 0:
            cell.get_text().set_ha("left")
    save(fig, symbol, "statistics")
