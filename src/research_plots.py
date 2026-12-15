"""Twelve CP04 figures per share from frozen scores and predictions only."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve

from .plots import BLUE, AMBER, TEAL, RED, INK, SOFT, PANEL, canvas, save
from .experiment import STOCKS, PREDICTIONS, C, R, ORDER, check_freeze, read

LABELS = dict(logistic="Logistic", forest="Random forest", xgb="XGBoost", ridge="Ridge",
              majority="Majority", direction="Last direction", frequency="Up frequency",
              zero="Zero return", mean="Mean return", previous="Last return")
CHARTS = ("classification", "regression", "confusion", "roc", "reliability", "prices",
          "returns", "residuals", "importance", "search", "rolling", "sensitivity")


def legend(ax, **kwargs):
    ax.legend(frameon=True, facecolor=PANEL, edgecolor=PANEL, fontsize=9, **kwargs)


def draw(s):
    c, r = read(s, C), read(s, R)
    a, b = c["champion"], r["champion"]
    d, q = [pd.read_csv(PREDICTIONS / s / f"{task}_test.csv", parse_dates=["target_date"])
            for task in (C, R)]
    d["symbol"], d["date"] = s, d.target_date
    p, y = d[a+"_p_up"], d.target_up
    true, forecast = q.target_return * 100, q[b+"_return"] * 100
    sessions = np.arange(1, len(d)+1)
    cm = c["test"][a]
    bounds = read(s, "features")["partitions"]["validation"]
    val_dates = pd.to_datetime([bounds["start"], bounds["last_target"]])
    val_scope = pd.DataFrame(dict(symbol=s, date=val_dates))
    both_scope = pd.concat([val_scope, d[["symbol", "date"]]])
    source = f"Test   /   {len(d)} observations   /   "
    folder = s + "/cp04"

    for task, results, metric, title, direction in [
        (C, c, "macro_f1", "Direction models", "Macro F1   /   Higher is better"),
        (R, r, "return_mae_pp", "Return models", "MAE in percentage points   /   Lower is better")]:
        fig, ax = canvas(both_scope, title, direction + "   /   Star marks the validation winner.")
        x = np.arange(6)
        for offset, stage, color in [(-.18, "validation", BLUE), (.18, "test", TEAL)]:
            v = [results[stage][n][metric] for n in ORDER[task]]
            bars = ax.bar(x+offset, v, width=.34, color=color, label=stage.title())
            ax.bar_label(bars, fmt="%.3f", padding=4, fontsize=8)
        ax.axvline(2.5, color=SOFT, lw=.7, ls="--")
        ax.set_xticks(x, [LABELS[n]+(" ★" if n == results["champion"] else "") for n in ORDER[task]])
        ax.set_ylim(0, 1 if task == C else ax.get_ylim()[1]*1.19)
        legend(ax, ncol=2, loc="upper left")
        save(fig, folder, task)

    fig, ax = canvas(d, "Direction counts", source + LABELS[a] + "   /   Up at 0.50 or higher")
    m = np.array(cm["confusion_matrix"])
    ax.grid(False)
    ax.imshow(m, cmap="Blues", vmin=0, vmax=m.max()*1.25, aspect="auto")
    for i, j in np.ndindex(2, 2):
        ax.text(j, i, str(m[i, j]), color=PANEL if m[i, j] < m.max()*.65 else INK,
                size=22, weight="bold", ha="center", va="center")
    ax.set_xticks([0, 1], ["Predicted non-up", "Predicted up"])
    ax.set_yticks([0, 1], ["Actual non-up", "Actual up"])
    fig.subplots_adjust(left=.17)
    save(fig, folder, "confusion")

    for name in ("roc", "reliability"):
        roc = name == "roc"
        fig, ax = canvas(d, "ROC curve" if roc else "How often did prices rise?",
                         source + LABELS[a] + ("   /   Fixed test scores" if roc else
                         "   /   Five probability bins, limited support. Labels show counts."))
        ax.plot([0, 1], [0, 1], ls="--", color=SOFT, label="Chance" if roc else "Perfect reliability")
        if roc:
            for prob, label, color in [(p, LABELS[a], TEAL), (d.direction_p_up, "Last direction", AMBER)]:
                fpr, tpr, _ = roc_curve(y, prob)
                auc = cm["roc_auc"] if color == TEAL else c["test"]["direction"]["roc_auc"]
                ax.plot(fpr, tpr, color=color, label=f"{label}   AUC {auc:.3f}")
            ax.set(xlabel="False positive rate", ylabel="True positive rate")
        else:
            for row in cm["reliability"]:
                if row["n"]:
                    point = row["mean_p"], row["frequency"]
                    ax.scatter(*point, s=row["n"]*5, color=TEAL)
                    ax.annotate(str(row["n"]), point, xytext=(10, 4), textcoords="offset points")
            ax.set(xlabel="Mean predicted up probability", ylabel="Observed up fraction")
        ax.set(xlim=(0, 1), ylim=(0, 1))
        legend(ax, loc="lower right")
        fig.subplots_adjust(bottom=.18)
        save(fig, folder, name)

    for name, title, unit, series in [
        ("prices", "Next official closing price", "IRR",
         [(q.target_price, "Actual", TEAL), (q[b+"_price"], LABELS[b], AMBER),
          (q.close, "Current close", BLUE)]),
        ("returns", "Next-session returns", "Return (%)",
         [(true, "Actual", TEAL), (forecast, LABELS[b], AMBER)]),
        ("rolling", "Trailing 20-session prediction error", "MAE (percentage points)",
         [((true-forecast).abs().rolling(20).mean(), LABELS[b], TEAL),
          (true.abs().rolling(20).mean(), "Zero return", BLUE),
          ((true-q.previous_return*100).abs().rolling(20).mean(), "Last return", AMBER)])]:
        fig, ax = canvas(d, title, source + "Each step is one observed target session. Calendar gaps vary.")
        for i, (values, label, color) in enumerate(series):
            ax.plot(sessions, values, color=color, label=label, lw=1.6, ls="--" if i==2 else "-")
        ax.set(xlabel="Target session in test block", ylabel=unit)
        ax.margins(x=.015, y=.22)
        legend(ax, loc="upper left", ncol=3)
        fig.subplots_adjust(bottom=.18, left=.11)
        save(fig, folder, name)

    fig, ax = canvas(d, "Return residuals", source + LABELS[b] + "   /   Actual minus estimate, percentage points")
    ax.hist(true-forecast, bins=25, color=BLUE, edgecolor=PANEL)
    ax.axvline(0, ls="--", color=AMBER)
    ax.set_ylabel("Observations")
    save(fig, folder, "residuals")

    fig, axes = canvas(d, "Permutation importance", source + "Mean of 10 shuffles per feature. Whiskers show one standard deviation.",
                       cols=2, size=(12, 6.4))
    fig.subplots_adjust(top=.68, left=.16, wspace=.55)
    for result, ax, factor, label in [(c, axes[0], 1, "Macro F1 loss"), (r, axes[1], 100, "MAE increase (pp)")]:
        items = result["importance"][:8][::-1]
        ax.barh([v["feature"] for v in items], [factor*v["mean"] for v in items],
                xerr=[factor*v["std"] for v in items], ecolor=SOFT, color=TEAL if factor == 1 else BLUE)
        ax.axvline(0, color=INK, lw=.7)
        ax.set_title(LABELS[result["diagnostic_model"]] + "   /   " + label, size=11)
    save(fig, folder, "importance")

    log = read(s, "experiment_log")["attempts"]
    fig, axes = canvas(val_scope, "Validation search", "Each point represents one configuration. Rings identify the chosen draw in each family.",
                       cols=2, size=(12, 5.7))
    fig.subplots_adjust(top=.65, bottom=.19)
    for task, ax, metric, label in [(C, axes[0], "macro_f1", "Macro F1"), (R, axes[1], "return_mae_pp", "MAE (pp)")]:
        ax.set_title(task.title()+"   /   "+label, size=11)
        for name, color in zip(ORDER[task][3:], [TEAL, AMBER, BLUE]):
            rows = [v for v in log if v["task"] == task and v["family"] == name and not v["failure"]]
            ax.scatter([v["draw"]+1 for v in rows], [v["validation"][metric] for v in rows],
                       color=color, label=LABELS[name], s=30)
            best = read(s, "model_selection")[task]["families"][name]
            ax.scatter(best["draw"]+1, best["validation"][metric], edgecolors=INK, s=90, facecolors="none")
        ax.set_xlabel("Configuration index within family")
        ax.set_ylim(ax.get_ylim()[0], ax.get_ylim()[1]+.28*np.ptp(ax.get_ylim()))
        legend(ax, ncol=3, loc="upper center", columnspacing=.7, handletextpad=.1)
    save(fig, folder, "search")

    slices = read(s, "sensitivity")["subsets"]
    fig, axes = canvas(d, "Sensitivity to reference breaks and gaps",
                       "Retrospective subsets of the same frozen test predictions. Each exclusion is applied separately.",
                       cols=2, size=(12, 5.7))
    fig.subplots_adjust(top=.65, bottom=.19)
    labels = [f"{label}\nn = {v['n']}" for label, v in zip(["All", "No break", "Gap ≤ 7 days"], slices.values())]
    for ax, task, model, key, title, color in [(axes[0], C, a, "macro_f1", "Macro F1", TEAL),
                                               (axes[1], R, b, "return_mae_pp", "Return MAE (pp)", BLUE)]:
        bars = ax.bar(labels, [v[task][model][key] for v in slices.values()], color=color, width=.62)
        ax.bar_label(bars, fmt="%.4f", padding=4)
        ax.set_title(LABELS[model] + "   /   " + title, fontsize=11)
        ax.set_ylim(0, 1 if task == C else ax.get_ylim()[1]*1.13)
    save(fig, folder, "sensitivity")


def generate():
    check_freeze("selection")
    check_freeze("evaluation")
    for s in STOCKS:
        draw(s)
        print(s, "12 CP04 figures", flush=True)
