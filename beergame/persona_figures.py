"""Bar charts comparing persona cohorts (e.g. undergraduates, master's students, professionals) that
played the same 2 x 2 design. Drawn from each experiment's results/chains.csv; no API calls.

Each bar is the mean of one condition in one cohort, as in that experiment's cell_means.csv: over
fitted participants for the weights alpha_N and alpha_I (OLS), over complete teams for cost, order
variance and bullwhip. The error bar is a 95% t interval across those participants or teams. The
intervals treat them as independent although one agent played several participants, so they are
too narrow. The underweighting panel shows the share of all
participants in a condition with alpha_N > alpha_I (Croson & Donohue 2006), so it has no interval.
"""
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from beergame.figures import AXIS, INK, INK2, header, mean_ci, style  # noqa: E402

# Default bar colours by position. Validated as an adjacent set with the dataviz palette validator
# (light surface: worst adjacent CVD Delta E 16.0, normal-vision 16.5). Contrast vs white is below 3:1
# for some, so single-measure charts carry value labels. Callers may pass styles {cohort: (colour, hatch)}
# so a cohort keeps its colour whatever else is drawn.
COHORT_COLORS = ["#257de0", "#184f95", "#f47230", "#a8481a", "#00b894"]
CONDITIONS = ["AC", "AE", "TC", "TE"]
CONDITION_TICKS = {"AC": "120 s\nNo Education", "AE": "120 s\nEducation",
                   "TC": "8 s\nNo Education", "TE": "8 s\nEducation"}
# column -> (panel title, y label, decimals for value labels)
METRICS = {
    "alpha_N": ("Supply-line weight αN", "αN (more negative = reacts more to orders in transit)", 3),
    "alpha_I": ("Inventory weight αI", "αI (more negative = reacts more to inventory)", 3),
    "total_cost": ("Total cost per team", "Cost (game units)", 0),
    "order_variance": ("Order variance", "Variance of weekly orders", 2),
    "bullwhip": ("Bullwhip ratio", "Upstream ÷ downstream order variance", 2),
    "underweighting": ("Participants underweighting the supply line", "% of participants with αN > αI", 0),
}
SIZE = (10, 5.625)  # 16:9 slide
NOTE = "Simulated participants (AI role-play), not human data."


def summarize(experiments: dict) -> pd.DataFrame:
    """One row per cohort x condition x metric: mean, 95% CI half-width, n (teams, or participants)."""
    rows = []
    for cohort, folder in experiments.items():
        chains = pd.read_csv(Path(folder) / "results" / "chains.csv")
        chains = chains[chains.status == "complete"] if "status" in chains else chains
        fits = pd.read_csv(Path(folder) / "results" / "role_fits.csv")
        fits = fits[(fits.method == "ols") & fits.fit_ok.astype(bool) & fits.chain_id.isin(chains.chain_id)]
        fits = fits.merge(chains[["chain_id", "condition"]], on="chain_id")
        for condition in CONDITIONS:
            teams = chains[chains.condition == condition]
            for col in METRICS:
                if col == "underweighting":
                    f = fits[fits.condition == condition]
                    under = (f.alpha_N > f.alpha_I)
                    mean, half, n = 100 * under.mean(), float("nan"), len(f)
                elif col in ("alpha_N", "alpha_I"):  # per participant, as in cell_means.csv
                    f = fits[fits.condition == condition][col]
                    (mean, half), n = mean_ci(f), int(f.notna().sum())
                else:
                    mean, half = mean_ci(teams[col])
                    n = int(teams[col].notna().sum())
                rows.append(dict(cohort=cohort, condition=condition, label=teams.condition_label.iloc[0],
                                 metric=col, mean=mean, ci95_half_width=half, n=n))
    return pd.DataFrame(rows)


def bars(ax, table: pd.DataFrame, metric: str, styles: dict, value_labels: bool):
    """Grouped bars: conditions on x, one bar per cohort, styles = {cohort: (colour, hatch)} in order."""
    title, ylabel, digits = METRICS[metric]
    cohorts = list(styles)
    width = 0.8 / len(cohorts)
    for i, (cohort, (color, hatch)) in enumerate(styles.items()):
        rows = table[(table.metric == metric) & (table.cohort == cohort)].set_index("condition").loc[CONDITIONS]
        x = [c + (i - (len(cohorts) - 1) / 2) * width for c in range(len(CONDITIONS))]
        ax.bar(x, rows["mean"], width=width, color=color, edgecolor="white", linewidth=1.5 if len(cohorts) < 5 else 1,
               hatch=hatch, label=cohort, zorder=2)
        if rows["ci95_half_width"].notna().any():
            ax.errorbar(x, rows["mean"], yerr=rows["ci95_half_width"], fmt="none", ecolor=INK,
                        elinewidth=1.2, capsize=0, zorder=3)
        if value_labels:
            for xi, m, h, n in zip(x, rows["mean"], rows["ci95_half_width"].fillna(0), rows["n"]):
                end = m + h if m >= 0 else m - h  # beyond the error bar, away from zero
                text = f"{round(m * n / 100)}/{n}" if metric == "underweighting" else f"{m:,.{digits}f}"
                ax.annotate(text, (xi, end), xytext=(0, 3 if m >= 0 else -3),
                            textcoords="offset points", ha="center", va="bottom" if m >= 0 else "top",
                            fontsize=8 if len(cohorts) < 5 else 6.5, color=INK2,
                            rotation=0 if len(cohorts) < 5 else 90)
    ax.axhline(0, color=AXIS, lw=1, zorder=1)
    ax.set_xticks(range(len(CONDITIONS)))
    ax.set_xticklabels([CONDITION_TICKS[c] for c in CONDITIONS], fontsize=9.5)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.margins(y=0.18)
    if metric in ("total_cost", "underweighting"):  # bars start at zero; zoom would mislead
        ax.set_ylim(bottom=0)
    return title


def legend(fig, styles, y):
    handles = [Patch(facecolor=c, edgecolor="white", hatch=h, label=name) for name, (c, h) in styles.items()]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.98, y), ncol=len(styles),
               fontsize=11 if len(styles) < 5 else 10, handleheight=1.4)


def footnote(fig, text):
    fig.text(0.02, 0.02, text, fontsize=9.5, color=INK2, va="bottom")


def draw(experiments: dict, out_dir, styles: dict = None) -> list:
    """experiments: {cohort name: experiment folder}, in display order. Writes PNGs and a CSV.
    styles: optional {cohort name: (colour, hatch or None)}; default COHORT_COLORS by position, no hatch."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    table = summarize(experiments)
    cohorts = list(experiments)
    styles = {c: (styles or {}).get(c, (COHORT_COLORS[i], None)) for i, c in enumerate(cohorts)}
    table.to_csv(out / "persona_bars.csv", index=False)
    style()
    teams = table[table.metric == "total_cost"].groupby("cohort").n.sum()
    sample = (f"{teams.iloc[0]} teams in each of {len(cohorts)} cohorts" if teams.nunique() == 1
              else ", ".join(f"{c} {teams[c]} teams" for c in cohorts))
    ci_note = ("Error bars: 95% intervals across the participants (weights) or teams (other measures) of each "
               "group; one agent played several participants, so they are too narrow.")
    paths = []

    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.subplots_adjust(top=0.84, bottom=0.09, left=0.05, right=0.99, wspace=0.28, hspace=0.42)
    header(fig, "Performance by persona and condition", ci_note)
    for ax, metric in zip(axes.flat, METRICS):
        ax.set_title(bars(ax, table, metric, styles, value_labels=False), fontsize=12.5)
        ax.set_ylabel(ax.get_ylabel(), fontsize=8.5)
    legend(fig, styles, 0.955)
    footnote(fig, f"{NOTE} {sample}. Underweighting: share of all fitted participants in the group.")
    paths.append(save(fig, out / "0_all_metrics.png"))

    for i, metric in enumerate(METRICS, start=1):
        fig, ax = plt.subplots(figsize=SIZE)
        fig.subplots_adjust(top=0.72, bottom=0.17, left=0.1, right=0.98)
        title = bars(ax, table, metric, styles, value_labels=True)
        sub = ("Bars: share of all fitted participants in the group. No interval." if metric == "underweighting"
               else ci_note.replace(" of each group;", "\nof each group.").replace(" one agent", " One agent"))
        header(fig, f"{title} by persona and condition", sub)
        legend(fig, styles, 0.83)
        footnote(fig, f"{NOTE} {sample}.")
        paths.append(save(fig, out / f"{i}_{metric}.png"))
    return paths + [out / "persona_bars.csv"]


def save(fig, path):
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path
