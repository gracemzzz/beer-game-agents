"""Presentation figures for a 2 x 2 factorial experiment, drawn from the CSVs that analyze.py writes.

Every figure carries a footnote saying what the data are: simulated participants (AI role-play)
or synthetic mock output. Values come from results/; the only new numbers are confidence
intervals across teams, the sign test over all participants (factorial.sign_test), the 0/1-coded
model of figure 19 (factorial.dummy_coded_model) and the
order variance relative to customer demand split by role (analysis.chain_outcomes'
bullwhip_vs_demand, before averaging over roles).
"""
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

# Colours from the dataviz reference palette: categorical slots 1-3 (validated as a set),
# its ink and its chrome greys. Control video = slot 1, education video = slot 2.
CONTROL, EDUCATION, OVERALL = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
VIDEO_COLOR = {0: CONTROL, 1: EDUCATION}
VIDEO_NAME = {0: "No Education", 1: "Education"}  # the owner's table terms; No Education = control video
# Decision times in the H1 chart: categorical slots 3 and 7 (aqua, violet), kept apart from the video
# colours. CVD Delta E (OKLab x100) >= 20 for protan, deutan and tritan; checked 2026-11-30.
TIME_COLOR = {0: "#00b894", 1: "#6a4ce2"}

OUTCOMES = {"alpha_N": "Supply-line weight \u03b1N", "alpha_I": "Inventory weight \u03b1I",
            "total_cost": "Total cost per team", "order_variance": "Order variance", "bullwhip": "Bullwhip ratio"}
SHORT = {"alpha_N": "supply-line weight", "alpha_I": "inventory weight", "total_cost": "total cost",
         "order_variance": "order variance", "bullwhip": "bullwhip"}
ROLES = ["retailer", "wholesaler", "distributor", "factory"]
ROLE_NAME = {"factory": "manufacturer"}  # the owner's slide wording (2026-12-04); the game calls it the brewery
SIZE = (10, 5.625)  # 16:9 slide
# Effects are scaled by the size of the outcome's average, so the sign stays the direction of change.
PERCENT_LABEL = "Effect as % of the size of the average over all four groups (above 0 = the value rose)"


def draw(results_dir, synthetic: bool) -> list:
    """Write every figure to results_dir/figures/ and return the paths."""
    results = Path(results_dir)
    if not (results / "cell_means.csv").exists():
        raise SystemExit(f"{results}/cell_means.csv not found: run analyze.py on a factorial experiment first.")
    data = load(results)
    out = results / "figures"
    out.mkdir(exist_ok=True)
    style()
    what = "SYNTHETIC mock-agent output, not data." if synthetic else \
        "Simulated participants (AI role-play), not human data."
    note = f"{what} {len(data['participants'])} participants in {len(data['chains'])} teams."
    figures = [("1_underweighting.png", fig_underweighting), ("2_group_means.png", fig_group_means),
               ("3_education_effect_by_time.png", fig_education_by_time),
               ("4_hypothesis_tests.png", fig_tests), ("5_agent_sets.png", fig_agent_sets),
               ("6_bullwhip_by_role.png", fig_bullwhip_by_role), ("7_manipulation_check.png", fig_quiz),
               ("8_time_effect_within_groups.png", lambda d: fig_within(d, "T")),
               ("9_education_effect_within_groups.png", lambda d: fig_within(d, "E")),
               ("10_h7_interaction_plot.png", fig_interaction), ("11_h1_summary.png", fig_h1),
               ("12_h1_control_groups.png", fig_h1_control_groups),
               ("13_h2_control_groups.png", fig_h2_control_groups),
               ("14_h3_control_groups.png", fig_h3_control_groups),
               ("15_h4_8s_groups.png", fig_h4_tight_groups),
               ("16_h4_both_times_averaged.png", fig_h4_averaged),
               ("17_h4_120s_groups.png", fig_h4_adequate_groups),
               ("18_h3b_bullwhip_by_link.png", fig_h3b_links),
               ("19_h1_time_and_education.png", fig_h1_moderation),
               ("20_h3b_chain_and_links.png", fig_h3b_chain)]
    paths = []
    for name, make in figures:
        fig = make(data)
        if fig is None:  # e.g. no squad split for API runs
            continue
        shown = getattr(fig, "shown", None)  # a figure that uses only part of the sample says so
        fig.text(0.02, 0.02 * SIZE[1] / fig.get_figheight(), f"{what} {shown}" if shown else note, fontsize=9.5,
                 color=INK2, va="bottom")
        fig.savefig(out / name, dpi=200)
        plt.close(fig)
        paths.append(out / name)
    return paths


# ------------------------------------------------------------------- data ----

def load(results: Path) -> dict:
    data = {name: pd.read_csv(results / f"{name}.csv")
            for name in ["cell_means", "chains", "hypothesis_tests", "role_fits", "weekly", "participants"]}
    for key, name in (("squads", "hypothesis_tests_by_squad"), ("simple", "simple_effects")):  # optional
        path = results / f"{name}.csv"
        data[key] = pd.read_csv(path) if path.exists() else None
    chains = data["chains"]
    if "status" in chains:
        data["chains"] = chains[chains.status == "complete"]
    cells = data["cell_means"]
    data["cell"] = {(int(r["T"]), int(r["E"])): r for _, r in cells.iterrows()}       # (T, E) -> row
    data["time"] = {t: data["cell"][(t, 0)]["label"].split(" + ")[0] for t in (0, 1)}  # 0 -> "120 s"
    data["grand"] = {col: cells[col].mean() for col in OUTCOMES}
    return data


def mean_ci(values) -> tuple:
    """Mean and half-width of a 95% t interval."""
    v = pd.Series(values).dropna()
    if len(v) < 2:
        return v.mean(), np.nan
    return v.mean(), stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))


def condition_of(data, t, e) -> str:
    return data["cell"][(t, e)]["condition"]


def cell_name(data, t, e) -> str:
    """A group in the owner's table terms, e.g. "8 s \u00d7 No Education" (No Education = the control video)."""
    return f"{data['time'][t]} \u00d7 {'Education' if e else 'No Education'}"


EDUCATION_TICKS = ["No\nEducation", "Education"]
EDUCATION_MINUS = "Education\nminus\nNo Education"


def signed(x, digits) -> str:
    return f"{x:+.{digits}f}".replace("-", "\u2212")


def fmt_p(p) -> str:
    if pd.isna(p):
        return "n/a"
    for bound in ("0.001", "0.01", "0.05"):  # significant results are reported as "p < bound"
        if p < float(bound):
            return "< " + bound.lstrip("0")
    return "= " + f"{p:.2f}".lstrip("0")


# ------------------------------------------------------------------ style ----

def style():
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 12, "axes.edgecolor": AXIS, "axes.linewidth": 1, "axes.labelcolor": INK2,
        "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left",
        "xtick.color": INK2, "ytick.color": INK2, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 1,
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "legend.frameon": False, "figure.facecolor": "white", "savefig.facecolor": "white",
    })


def header(fig, title, subtitle):
    fig.text(0.02, 0.965, title, fontsize=16, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.905, subtitle, fontsize=11, color=INK2, va="top", linespacing=1.4)


def time_ticks(data):
    return [f"{data['time'][0]}\n(adequate)", f"{data['time'][1]}\n(tight)"]


def video_legend(fig, y=0.80):
    handles = [Line2D([], [], color=VIDEO_COLOR[e], lw=2, marker="o", ms=8, mec="white", mew=2,
                      label=VIDEO_NAME[e]) for e in (0, 1)]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.98, y), ncol=2, fontsize=11)


# ---------------------------------------------------------------- figures ----

def fig_underweighting(data):
    from .factorial import sign_test
    fits = data["role_fits"]
    fits = fits[(fits.method == "ols") & fits.fit_ok]
    result = sign_test(fits)
    fig, ax = plt.subplots(figsize=SIZE)
    fig.subplots_adjust(top=0.76, bottom=0.17, left=0.09, right=0.97)
    header(fig, f"{result['underweighting_n']} of {result['participants_fitted']} participants underweighted "
           f"the supply line (sign test p {fmt_p(result['sign_test_p'])})",
           "Each dot: one participant's two weights from Croson & Donohue's (2006) regression, Eq. 6, weeks "
           f"1\u2013{int(fits.weeks_used.max())}.\nAbove the line: a case on order cuts the next order less "
           "than a case in stock (\u03b1N > \u03b1I).")
    lo = min(fits.alpha_I.min(), fits.alpha_N.min()) - 0.05
    hi = max(fits.alpha_I.max(), fits.alpha_N.max(), 0) + 0.05
    ax.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls="--", zorder=1)
    ax.text(0.02, -0.02, "On the line: \u03b1N = \u03b1I,\nsupply line fully counted", color=INK2,
            fontsize=10, ha="left", va="top")
    ax.scatter(fits.alpha_I, fits.alpha_N, s=60, color=OVERALL, edgecolor="white", linewidth=1.5, zorder=2)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.grid(axis="x")
    ax.set_xlabel("Inventory weight \u03b1I (change in order per extra case in stock)")
    ax.set_ylabel("Supply-line weight \u03b1N\n(per extra case on order)")
    return fig


def fig_group_means(data):
    chains = data["chains"]
    fig, axes = plt.subplots(1, len(OUTCOMES), figsize=SIZE)
    fig.subplots_adjust(top=0.70, bottom=0.2, left=0.06, right=0.98, wspace=0.5)
    header(fig, "Group means by decision time and video",
           f"Dots: group means. Bars: 95% confidence intervals across the {len(chains) // 4} teams of each group.\n"
           "The intervals treat teams as independent; one agent played several students, so they are too narrow.")
    for ax, (col, name) in zip(axes, OUTCOMES.items()):
        for e, shift in ((0, -0.04), (1, 0.04)):
            stats_ = [mean_ci(chains[chains.condition == condition_of(data, t, e)][col]) for t in (0, 1)]
            ax.errorbar([shift, 1 + shift], [m for m, _ in stats_], yerr=[h for _, h in stats_],
                        color=VIDEO_COLOR[e], lw=2, marker="o", ms=8, mec="white", mew=2,
                        elinewidth=1.5, capsize=0)
        ax.set_title(name.replace(" per team", "").replace(" weight ", "\nweight "), fontsize=11.5)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(time_ticks(data), fontsize=9.5)
        ax.set_xlim(-0.35, 1.35)
        ax.tick_params(axis="y", labelsize=10)
    video_legend(fig)
    return fig


def fig_education_by_time(data):
    chains = data["chains"]
    tests = data["hypothesis_tests"].set_index("hypothesis")
    fig, axes = plt.subplots(1, 2, figsize=SIZE)
    fig.subplots_adjust(top=0.68, bottom=0.17, left=0.09, right=0.97, wspace=0.3)
    header(fig, "Education effect at each decision time (H7)",
           "Bars: education video minus control video, with 95% intervals across matched blocks.\n"
           "H7 asks whether the two bars differ.")
    for ax, col, h7 in ((axes[0], "alpha_N", "H7 (supply line)"), (axes[1], "total_cost", "H7 (cost)")):
        effects = []
        for t in (0, 1):
            pair = chains[chains.condition.isin([condition_of(data, t, 0), condition_of(data, t, 1)])]
            wide = pair.pivot_table(index="block_id", columns="condition", values=col)
            effects.append(mean_ci(wide[condition_of(data, t, 1)] - wide[condition_of(data, t, 0)]))
        x = np.array([0, 1])
        ax.bar(x, [m for m, _ in effects], width=0.38, color=EDUCATION, edgecolor="white", linewidth=2)
        ax.errorbar(x, [m for m, _ in effects], yerr=[h for _, h in effects], fmt="none",
                    ecolor=INK, elinewidth=1.5, capsize=0)
        ax.axhline(0, color=INK, lw=1)
        digits = 3 if col.startswith("alpha_") else 0
        for xi, (m, _) in zip(x, effects):
            ax.text(xi + 0.22, m, signed(m, digits), va="center", ha="left", color=INK, fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels([f"at {data['time'][0]} (adequate)", f"at {data['time'][1]} (tight)"])
        ax.set_xlim(-0.6, 1.8)
        title = OUTCOMES[col]
        if h7 in tests.index:
            title += (f"\n{data['time'][1]} bar minus {data['time'][0]} bar: "
                      f"{signed(tests.loc[h7, 'estimate'], digits)}, Holm p {fmt_p(tests.loc[h7, 'p_holm'])}")
        if f"{h7} agent-clustered" in tests.index:
            title += f"\n(agents as clusters: p {fmt_p(tests.loc[f'{h7} agent-clustered', 'p'])})"
        ax.set_title(title, fontsize=12)
        ax.set_ylabel(f"Change in {SHORT[col]}")
    return fig


def fig_interaction(data):
    """Classic moderation plot for H7: group means by decision time, one line per video.
    The bracket at each time is the education effect there; the interaction is the 8 s bracket
    minus the 120 s bracket, which equals the H7 estimate in a balanced design."""
    chains = data["chains"]
    tests = data["hypothesis_tests"].set_index("hypothesis")
    k = len(chains) // 4
    fig, axes = plt.subplots(1, 2, figsize=SIZE)
    fig.subplots_adjust(top=0.62, bottom=0.17, left=0.1, right=0.97, wspace=0.32)
    header(fig, "H7: does decision time moderate the education effect?",
           f"Dots: group means, with 95% intervals across the {k} teams of each group. Brackets: Education "
           "minus No Education.\nModeration means the two brackets differ (the lines are not parallel). "
           f"Interaction = {data['time'][1]} bracket minus {data['time'][0]} bracket.")
    panels = ((axes[0], "alpha_N", "H7 (supply line)", "Group mean (higher = weaker\nreaction to beer on order)"),
              (axes[1], "total_cost", "H7 (cost)", "Group mean"))
    for ax, col, h7, ylabel in panels:
        digits = 3 if col.startswith("alpha_") else 0
        means = {(t, e): data["cell"][(t, e)][col] for t in (0, 1) for e in (0, 1)}
        for e, shift in ((0, -0.03), (1, 0.03)):
            half = [mean_ci(chains[chains.condition == condition_of(data, t, e)][col])[1] for t in (0, 1)]
            ax.errorbar([shift, 1 + shift], [means[(0, e)], means[(1, e)]], yerr=half, color=VIDEO_COLOR[e],
                        lw=2, marker="o", ms=8, mec="white", mew=2, elinewidth=1.2, capsize=0, zorder=3)
        ax.set_xlim(-0.6, 1.6)
        ax.set_ylim(ax.get_ylim())  # freeze limits so the label angles below stay true
        upper = 0 if means[(0, 0)] + means[(1, 0)] > means[(0, 1)] + means[(1, 1)] else 1
        for e in (0, 1):  # direct labels along the middle of each line, on the side away from the gap
            (x0, y0), (x1, y1) = ax.transData.transform([(0, means[(0, e)]), (1, means[(1, e)])])
            angle = np.arctan2(y1 - y0, x1 - x0)
            away = 1 if e == upper else -1
            ax.annotate(VIDEO_NAME[e], (0.5, (means[(0, e)] + means[(1, e)]) / 2),
                        xytext=(-7 * away * np.sin(angle), 7 * away * np.cos(angle)), textcoords="offset points",
                        rotation=np.degrees(angle), rotation_mode="anchor", ha="center",
                        va="bottom" if away == 1 else "top", color=INK, fontsize=10.5)
        for t, x, side in ((0, -0.16, "right"), (1, 1.16, "left")):  # education effect at each time
            lo, hi = sorted([means[(t, 0)], means[(t, 1)]])
            ax.plot([x, x], [lo, hi], color=INK2, lw=1.2)
            tick = 0.03 if side == "left" else -0.03
            for y in (lo, hi):
                ax.plot([x, x - tick], [y, y], color=INK2, lw=1.2)
            ax.text(x + (0.04 if side == "left" else -0.04), (lo + hi) / 2,
                    signed(means[(t, 1)] - means[(t, 0)], digits), ha=side, va="center", color=INK, fontsize=12)
        title = OUTCOMES[col]
        if h7 in tests.index:
            p_holm = tests.loc[h7, "p_holm"]
            title += (f"\nInteraction {signed(tests.loc[h7, 'estimate'], digits)}, adjusted p {fmt_p(p_holm)}"
                      f" ({'significant' if p_holm < 0.05 else 'not significant'})")
        ax.set_title(title, fontsize=12)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(time_ticks(data))
        ax.set_ylabel(ylabel, fontsize=10.5)
    video_legend(fig, y=0.81)
    return fig


def test_rows(data):
    """Hypothesis rows grouped by factor, as (group title, [(hypothesis, outcome)])."""
    tight, adequate = data["time"][1], data["time"][0]
    return [(f"Decision time: {tight} minus {adequate}",
             [("H1 (supply line)", "alpha_N"), ("H1 (inventory)", "alpha_I"), ("H2", "total_cost"),
              ("H3a", "order_variance"), ("H3b", "bullwhip")]),
            ("Education: education minus control video",
             [("H4 (supply line)", "alpha_N"), ("H4 (inventory)", "alpha_I"), ("H5", "total_cost"),
              ("H6a", "order_variance"), ("H6b", "bullwhip")]),
            (f"Interaction: education effect at {tight} minus at {adequate}",
             [("H7 (supply line)", "alpha_N"), ("H7 (inventory)", "alpha_I"), ("H7 (cost)", "total_cost")])]


def row_layout(data):
    """y positions (top to bottom) for group headers and hypothesis rows."""
    y, headers, rows = 0, [], []
    for title, items in test_rows(data):
        headers.append((y, title))
        y -= 1
        for hyp, col in items:
            rows.append((y, hyp, col))
            y -= 1
        y -= 0.3
    return headers, rows, y


def effects_axes(data, ax, xlabel):
    headers, rows, bottom = row_layout(data)
    for y, title in headers:
        ax.text(0.0, y, title, transform=ax.get_yaxis_transform(), fontweight="bold", color=INK,
                fontsize=10.5, va="center")
    ax.set_yticks([y for y, _, _ in rows])
    ax.set_yticklabels([f"{hyp.split(' ')[0]}  {SHORT[col]}" for _, hyp, col in rows], fontsize=10)
    ax.set_ylim(bottom + 0.3, 0.6)
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.axvline(0, color=INK, lw=1)
    ax.set_xlabel(xlabel)
    return rows


def fig_tests(data):
    tests = data["hypothesis_tests"].set_index("hypothesis")
    fig, ax = plt.subplots(figsize=SIZE)
    fig.subplots_adjust(top=0.78, bottom=0.17, left=0.17, right=0.86)
    header(fig, "All hypothesis tests, as a share of the average outcome",
           "Dots: estimates. Dark lines: 95% intervals with teams as clusters (the planned test). Grey bands\n"
           "(weights only): agents as clusters. Weights are negative, so above 0 = weaker reaction. Right: Holm p.")
    rows = effects_axes(data, ax, PERCENT_LABEL)
    for y, hyp, col in rows:
        if hyp not in tests.index:
            continue
        scale = 100 / abs(data["grand"][col])
        r = tests.loc[hyp]
        half = stats.t.ppf(0.975, r.df) * r.se
        agent = f"{hyp} agent-clustered"
        if agent in tests.index:
            a = tests.loc[agent]
            ah = stats.t.ppf(0.975, a.df) * a.se
            ax.plot([(a.estimate - ah) * scale, (a.estimate + ah) * scale], [y, y], color=GRID,
                    lw=9, solid_capstyle="round", zorder=1)
        ax.plot([(r.estimate - half) * scale, (r.estimate + half) * scale], [y, y], color=INK, lw=2,
                solid_capstyle="round", zorder=2)
        ax.plot(r.estimate * scale, y, "o", color=INK, ms=8, mec="white", mew=2, zorder=3)
        ax.text(1.02, y, fmt_p(r.p_holm), transform=ax.get_yaxis_transform(), va="center", color=INK, fontsize=11)
    ax.text(1.02, 0.6, "p (Holm)", transform=ax.get_yaxis_transform(), va="center", color=INK2, fontsize=11)
    return fig


def fig_agent_sets(data):
    squads = data["squads"]
    if squads is None:
        return None
    fig, ax = plt.subplots(figsize=SIZE)
    fig.subplots_adjust(top=0.76, bottom=0.17, left=0.17, right=0.97)
    names = list(dict.fromkeys(squads.group))
    blocks = squads.groupby("group").blocks.first()
    header(fig, "Each effect estimated separately in the two independent agent sets",
           f"{names[0][0].upper() + names[0][1:]} and {names[1]} are different agents playing different teams "
           f"({blocks[names[0]]} and {blocks[names[1]]} blocks).\n"
           "An effect that replicates has the same sign in both.")
    rows = effects_axes(data, ax, PERCENT_LABEL)
    est = squads.set_index(["group", "hypothesis"]).estimate
    for y, hyp, col in rows:
        scale = 100 / abs(data["grand"][col])
        xs = [est.get((g, hyp), np.nan) * scale for g in names]
        ax.plot(xs, [y, y], color=AXIS, lw=1, zorder=1)
        ax.plot(xs[0], y, "o", color=INK, ms=9, mec="white", mew=2, zorder=3)
        ax.plot(xs[1], y, "o", color="white", ms=8, mec=INK, mew=2, zorder=3)
    handles = [Line2D([], [], ls="", marker="o", ms=9, color=INK, mec="white", mew=2, label=names[0]),
               Line2D([], [], ls="", marker="o", ms=8, color="white", mec=INK, mew=2, label=names[1])]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.98, 0.80), ncol=2, fontsize=11)
    return fig


def fig_h1(data):
    """H1 alone, for a slide: the planned test and its checks, one dot and 95% interval per row."""
    tests = data["hypothesis_tests"].set_index("hypothesis")
    h1 = "H1 (supply line)"
    if h1 not in tests.index:
        return None
    rows = [("Planned test\n(all participants)", tests.loc[h1, "estimate"], tests.loc[h1, "se"],
             tests.loc[h1, "df"], f"Holm p {fmt_p(tests.loc[h1, 'p_holm'])}")]
    if f"{h1} agent-clustered" in tests.index:
        r = tests.loc[f"{h1} agent-clustered"]
        rows.append(("Counting each AI agent\nas one unit", r.estimate, r.se, r.df, f"p {fmt_p(r.p)}"))
    if data["squads"] is not None:
        for r in data["squads"][data["squads"].hypothesis == h1].itertuples():
            # weights are tested on chains - 1 df; each block holds one chain per cell
            rows.append((f"{r.group[0].upper() + r.group[1:]} agents only", r.estimate, r.se,
                         4 * r.blocks - 1, f"p {fmt_p(r.p)}"))
    fig, ax = plt.subplots(figsize=SIZE)
    fig.subplots_adjust(top=0.77, bottom=0.2, left=0.25, right=0.8)
    header(fig, "H1: does the tight deadline weaken the reaction to beer on order?",
           f"Effect on the supply-line weight αN: {data['time'][1]} minus {data['time'][0]}, averaged over "
           "both videos. Lines: 95% confidence intervals.\nAbove 0 = players react less to beer already on "
           "order, as H1 predicts. An interval that crosses 0 is not significant.")
    ys = [0] + [-1.4 - i for i in range(len(rows) - 1)]
    for y, (label, est, se, df, p) in zip(ys, rows):
        half = stats.t.ppf(0.975, df) * se
        ax.plot([est - half, est + half], [y, y], color=INK, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(est, y, "o", color=INK, ms=10, mec="white", mew=2, zorder=3)
        for x, text in ((1.03, signed(est, 3)), (1.17, p)):
            ax.text(x, y, text, transform=ax.get_yaxis_transform(), va="center", color=INK, fontsize=12,
                    fontweight="bold" if y == 0 else "normal")
    if len(rows) > 1:
        ax.axhline(-0.7, color=AXIS, lw=1)
        ax.text(-0.02, -0.85, "Checks", transform=ax.get_yaxis_transform(), ha="right", va="center",
                color=INK2, fontsize=10.5, fontstyle="italic")
    for x, text in ((1.03, "Effect"), (1.17, "p")):
        ax.text(x, 0.62, text, transform=ax.get_yaxis_transform(), va="center", color=INK2, fontsize=10.5)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=11.5, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(ys[-1] - 0.6, 0.75)
    ax.axvline(0, color=INK, lw=1, zorder=1)
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.set_xlabel(f"Change in supply-line weight αN ({data['time'][1]} minus {data['time'][0]})")
    return fig


def fig_h1_control_groups(data):
    """H1 read as two groups (the owner's reading): 8 s + control vs 120 s + control."""
    cells = [(0, 0), (1, 0)]
    return weights_pair(data, [[c] for c in cells], [cell_name(data, *c) for c in cells], TIME_COLOR,
                        time_ticks(data), simple_result(data, "T", "E=0"),
                        "H1: does a tight deadline weaken the reaction to beer on order?",
                        pair_subtitle(data, "No Education groups only", cells, "H1 (supply line)", "both videos"),
                        group_minus(data["time"][1], data["time"][0]))


def fig_h1_moderation(data):
    """H1 with the moderator: all four groups, W = a + b*T + c*E + d*(T x E) with T and E coded 0/1.
    Left: every participant's two weights. Right: the four group averages of alpha_N, one line per
    video; each line's slope is the time effect for that video, and d is the difference of the slopes."""
    from .factorial import dummy_coded_model, sign_test
    chains = data["chains"]
    factors = {condition_of(data, t, e): {"T": t, "E": e} for t in (0, 1) for e in (0, 1)}
    fits = data["role_fits"]
    fits = fits[(fits.method == "ols") & fits.fit_ok].merge(chains[["chain_id", "block_id", "condition"]],
                                                            on="chain_id")
    model = dummy_coded_model(fits, "alpha_N", factors, cluster="chain_id")
    # the same model with E coded the other way round: its b is the time effect with education
    flipped = {c: {"T": f["T"], "E": 1 - f["E"]} for c, f in factors.items()}
    slope_p = {0: model["b"]["p"], 1: dummy_coded_model(fits, "alpha_N", flipped, cluster="chain_id")["b"]["p"]}
    teams = (chains.condition == condition_of(data, 0, 0)).sum()
    means = {(t, e): data["cell"][(t, e)]["alpha_N"] for t in (0, 1) for e in (0, 1)}
    slope = {e: means[(1, e)] - means[(0, e)] for e in (0, 1)}
    short, long_ = data["time"][1], data["time"][0]

    def term(name):
        return f"{signed(model[name]['estimate'], 3)} (p {fmt_p(model[name]['p'])})"

    fig, (left, right) = plt.subplots(1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.2, 1]})
    fig.subplots_adjust(top=0.6, bottom=0.15, left=0.09, right=0.97, wspace=0.4)
    header(fig, "H1 with education: does education change the effect of a tight deadline?",
           f"W = a + b·T + c·E + d·(T × E).  W: a participant's supply-line weight αN.  "
           f"T = 1 for {short}, 0 for {long_}.  E = 1 for Education, 0 for No Education.\n"
           f"b = {term('b')}: {short} minus {long_}, No Education.    "
           f"c = {term('c')}: Education minus No Education, at {long_}.\n"
           f"d = {term('d')}: the moderation = ({short} minus {long_}, Education) minus "
           f"({short} minus {long_}, No Education).\n"
           f"All four groups, {4 * teams} participants ({teams} teams) each. Right: 95% intervals across teams; "
           "p unadjusted.")

    lo = min(fits.alpha_I.min(), fits.alpha_N.min()) - 0.05
    hi = max(fits.alpha_I.max(), fits.alpha_N.max(), 0) + 0.05
    left.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls="--", zorder=1)
    left.text(0.03, 0.97, "On the dashed line: αN = αI,\nsupply line fully counted", color=INK2,
              fontsize=9.5, ha="left", va="top", transform=left.transAxes)
    handles = []
    for e in (0, 1):
        for t in (0, 1):  # colour = video; hollow = the longer time, filled = the shorter time
            part = fits[fits.condition == condition_of(data, t, e)]
            face = VIDEO_COLOR[e] if t else "white"
            left.scatter(part.alpha_I, part.alpha_N, s=26, facecolor=face, edgecolor=VIDEO_COLOR[e],
                         linewidth=1.1, zorder=2 + t)
            handles.append(Line2D([], [], ls="", marker="o", ms=6.5, mfc=face, mec=VIDEO_COLOR[e], mew=1.2,
                                  label=cell_name(data, t, e)))
    left.set_xlim(lo, hi)
    left.set_ylim(lo, hi)
    left.grid(axis="x")
    result = sign_test(fits)
    left.set_title(f"Each dot: one participant\n{result['underweighting_n']} of "
                   f"{result['participants_fitted']} underweighted the supply line\n(above the line; sign "
                   f"test p {fmt_p(result['sign_test_p'])})", fontsize=12)
    left.set_xlabel("Inventory weight αI (per extra case in stock)", fontsize=10.5)
    left.set_ylabel("Supply-line weight αN (per extra case on order)", fontsize=10.5)
    left.legend(handles=handles, loc="lower right", fontsize=9.5, handletextpad=0.2, labelspacing=0.3)

    for e, shift in ((0, -0.03), (1, 0.03)):
        half = [mean_ci(chains[chains.condition == condition_of(data, t, e)]["alpha_N"])[1] for t in (0, 1)]
        right.errorbar([shift, 1 + shift], [means[(0, e)], means[(1, e)]], yerr=half, color=VIDEO_COLOR[e],
                       lw=2, marker="o", ms=9, mec="white", mew=2, elinewidth=1.3, capsize=0, zorder=3,
                       mfc=VIDEO_COLOR[e])
        right.text(-0.12, means[(0, e)], signed(means[(0, e)], 3), ha="right", va="center", color=INK,
                   fontsize=11)
        right.text(1.12, means[(1, e)], signed(means[(1, e)], 3), ha="left", va="center", color=INK, fontsize=11)
        right.text(1.85, means[(1, e)], f"{VIDEO_NAME[e]}:\n{short} minus {long_}\n= {signed(slope[e], 3)}, p {fmt_p(slope_p[e])}",
                   ha="left", va="center", color=INK, fontsize=10, linespacing=1.25)
    right.set_title("Average supply-line weight αN\nDifference between the two lines' slopes:\n"
                    f"d = {signed(model['d']['estimate'], 3)}, p {fmt_p(model['d']['p'])}", fontsize=12)
    right.set_xticks([0, 1])
    right.set_xticklabels(time_ticks(data))
    right.set_xlim(-0.8, 3.7)
    right.set_ylabel("Average αN (higher = weaker\nreaction to beer on order)", fontsize=10.5)
    return fig


def fig_h4_tight_groups(data):
    """H4 read as two groups (the owner's choice, 2026-11-30): 8 s + education vs 8 s + control."""
    cells = [(1, 0), (1, 1)]
    return weights_pair(data, [[c] for c in cells], [cell_name(data, *c) for c in cells], VIDEO_COLOR,
                        EDUCATION_TICKS, simple_result(data, "E", "T=1"),
                        "H4: does education strengthen the reaction to beer on order?",
                        pair_subtitle(data, f"{data['time'][1]} groups only", cells, "H4 (supply line)",
                                      "both decision times"),
                        EDUCATION_MINUS)


def fig_h4_adequate_groups(data):
    """H4 at the adequate time: 120 s + education vs 120 s + control (the other column of the owner's table)."""
    cells = [(0, 0), (0, 1)]
    return weights_pair(data, [[c] for c in cells], [cell_name(data, *c) for c in cells], VIDEO_COLOR,
                        EDUCATION_TICKS, simple_result(data, "E", "T=0"),
                        "H4: does education strengthen the reaction to beer on order?",
                        pair_subtitle(data, f"{data['time'][0]} groups only", cells, "H4 (supply line)",
                                      "both decision times"),
                        EDUCATION_MINUS)


def fig_h4_averaged(data):
    """H4 as in the written plan: education vs control video, averaged over both decision times (all teams)."""
    tests = data["hypothesis_tests"].set_index("hypothesis")
    h4 = "H4 (supply line)"
    result = (tests.loc[h4, "estimate"], f"Holm p {fmt_p(tests.loc[h4, 'p_holm'])}") if h4 in tests.index else None
    n = (data["chains"].condition == condition_of(data, 0, 0)).sum() * 2
    times = f"{data['time'][0]} and {data['time'][1]}"
    return weights_pair(data, [[(0, 0), (1, 0)], [(0, 1), (1, 1)]],
                        [f"No Education ({times})", f"Education ({times})"], VIDEO_COLOR, EDUCATION_TICKS, result,
                        "H4: does education strengthen the reaction to beer on order?",
                        f"Both decision times averaged: all four groups, No Education vs Education, {4 * n} "
                        f"participants ({n} teams) on each side.\nRight: small open dots = each deadline's group; "
                        "large dots = their average, with 95% intervals across teams; Holm-adjusted p.\nThis is "
                        "the written plan's H4 test, fixed before the results were seen.",
                        EDUCATION_MINUS)


def simple_result(data, factor, within):
    """(estimate, p text) for alpha_N from simple_effects.csv, or None."""
    simple = data["simple"]
    if simple is None:
        return None
    row = simple[(simple.effect == factor) & (simple.within == within) & (simple.outcome == "alpha_N")]
    return (row.iloc[0].estimate, f"p {fmt_p(row.iloc[0].p)}") if len(row) else None


def pair_subtitle(data, scope, cells, planned, plan_scope) -> str:
    tests = data["hypothesis_tests"].set_index("hypothesis")
    teams = (data["chains"].condition == condition_of(data, *cells[0])).sum()
    written = ""
    if planned in tests.index:
        written = (f"; written plan ({plan_scope} averaged): {signed(tests.loc[planned, 'estimate'], 3)}, "
                   f"Holm p {fmt_p(tests.loc[planned, 'p_holm'])}")
    return (f"{scope}: {cell_name(data, *cells[0])} vs {cell_name(data, *cells[1])}, {4 * teams} "
            f"participants ({teams} teams) each.\nRight: averages of the individual weights, with 95% intervals "
            "across teams; p unadjusted.\nThis comparison was chosen after the results were seen" + written + ".")


def weights_pair(data, groups, names, colors, ticks, result, title, subtitle, minus):
    """Two groups compared on the supply-line weight, as in Croson & Donohue (2006).
    groups: [[cells of the baseline group], [cells of the other group]], each cell a (T, E) pair.
    Left: each participant's own two weights (as in figure 1, these participants only).
    Right: the group averages of the individual alpha_N, with 95% intervals across teams, and the
    difference; result = (estimate, p text) for the title."""
    from .factorial import sign_test
    chains = data["chains"]
    conditions = {i: [condition_of(data, *c) for c in groups[i]] for i in (0, 1)}
    fits = data["role_fits"]
    fits = fits[(fits.method == "ols") & fits.fit_ok].merge(chains[["chain_id", "condition"]], on="chain_id")
    part = {i: fits[fits.condition.isin(conditions[i])] for i in (0, 1)}
    teams = sum(chains.condition.isin(conditions[i]).sum() for i in (0, 1))

    fig, (left, right) = plt.subplots(1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.35, 1]})
    fig.subplots_adjust(top=0.63, bottom=0.15, left=0.09, right=0.97, wspace=0.42)
    header(fig, title, subtitle)

    both = pd.concat([part[0], part[1]])
    lo = min(both.alpha_I.min(), both.alpha_N.min()) - 0.05
    hi = max(both.alpha_I.max(), both.alpha_N.max(), 0) + 0.05
    left.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls="--", zorder=1)
    left.text(0.03, 0.97, "On the dashed line: \u03b1N = \u03b1I,\nsupply line fully counted", color=INK2,
              fontsize=9.5, ha="left", va="top", transform=left.transAxes)
    for i in (0, 1):
        left.scatter(part[i].alpha_I, part[i].alpha_N, s=42 if len(both) <= 120 else 30, color=colors[i],
                     edgecolor="white", linewidth=1.2 if len(both) <= 120 else 0.8, zorder=2)
    left.set_xlim(lo, hi)
    left.set_ylim(lo, hi)
    left.grid(axis="x")
    result_all = sign_test(both)
    left.set_title(f"Each dot: one participant\n{result_all['underweighting_n']} of "
                   f"{result_all['participants_fitted']} underweighted the supply line\n(above the line; sign "
                   f"test p {fmt_p(result_all['sign_test_p'])})", fontsize=12)
    left.set_xlabel("Inventory weight \u03b1I (per extra case in stock)", fontsize=10.5)
    left.set_ylabel("Supply-line weight \u03b1N (per extra case on order)", fontsize=10.5)

    stats_ = {i: mean_ci(chains[chains.condition.isin(conditions[i])]["alpha_N"]) for i in (0, 1)}
    right.plot([0, 1], [stats_[0][0], stats_[1][0]], color=AXIS, lw=1.5, zorder=1)
    for i in (0, 1):
        m, half = stats_[i]
        right.errorbar([i], [m], yerr=[half], fmt="o", color=colors[i], ms=10, mec="white", mew=2,
                       elinewidth=2, capsize=0, zorder=3)
        right.text(i + 0.1, m, signed(m, 3), ha="left", va="center", color=INK, fontsize=11.5)
        if len(groups[i]) > 1:  # a pooled side: show the groups it averages
            for t, e in groups[i]:
                value = data["cell"][(t, e)]["alpha_N"]
                right.plot(i - 0.17, value, "o", ms=7, mfc="white", mec=colors[i], mew=1.8, zorder=3)
                right.text(i - 0.25, value, data["time"][t], ha="right", va="center", color=INK2, fontsize=9)
    difference_bracket(right, stats_[0][0], stats_[1][0], 3, minus)
    title = "Average supply-line weight \u03b1N"
    if result:
        title += f"\nDifference: {signed(result[0], 3)}, {result[1]}"
    right.set_title(title, fontsize=12)
    right.set_xticks([0, 1])
    right.set_xticklabels(ticks)
    right.set_xlim(-0.75 if max(len(g) for g in groups) > 1 else -0.4, 2.3)
    right.set_ylabel("Average \u03b1N (higher = weaker\nreaction to beer on order)",
                     fontsize=10.5)

    handles = [Line2D([], [], ls="", marker="o", ms=8, color=colors[i], mec="white", mew=1.2, label=names[i])
               for i in (0, 1)]
    left.legend(handles=handles, loc="lower right", fontsize=10, handletextpad=0.3)
    if teams < len(chains):
        fig.shown = (f"This chart uses {4 * teams} of the {len(data['participants'])} participants "
                     f"({teams} of {len(chains)} teams).")
    else:
        fig.shown = (f"This chart uses all {len(data['participants'])} participants ({teams} teams): "
                     f"{len(part[0])} on each side.")
    return fig


def fig_h3_control_groups(data):
    """H3 read as two groups (the owner's reading): order variance (H3a) and bullwhip ratio (H3b),
    8 s + control vs 120 s + control. Each panel: the matched pairs of teams (same customer demand),
    which is what the test compares, with the two averages and their difference on top."""
    simple = data["simple"]
    if simple is None:
        return None
    effects = simple[(simple.effect == "T") & (simple.within == "E=0")].set_index("outcome")
    planned = data["hypothesis_tests"].set_index("hypothesis")
    chains = data["chains"]
    groups = {t: condition_of(data, t, 0) for t in (0, 1)}
    names = {t: cell_name(data, t, 0) for t in (0, 1)}
    teams = {t: (chains.condition == groups[t]).sum() for t in (0, 1)}
    fig, axes = plt.subplots(1, 2, figsize=SIZE)
    fig.subplots_adjust(top=0.6, bottom=0.15, left=0.08, right=0.97, wspace=0.3)
    written = ""
    if {"H3a", "H3b"} <= set(planned.index):
        a, b = planned.loc["H3a"], planned.loc["H3b"]
        written = (f". Written plan (both videos averaged): H3a {signed(a.estimate, 2)}, Holm p {fmt_p(a.p_holm)}; "
                   f"H3b {signed(b.estimate, 2)}, Holm p {fmt_p(b.p_holm)}")
    header(fig, "H3: does a tight deadline make orders more variable?",
           f"No Education groups only: {names[0]} vs {names[1]}, {teams[0]} teams ({4 * teams[0]} participants) "
           "each.\nSmall dots and grey lines: pairs of teams that faced the same customer demand. Large dots: "
           "averages. p unadjusted.\nChosen after the results were seen" + written + ".")
    panels = (("order_variance", "H3a: order variance", "Order variance (cases\u00b2),\naverage of the 4 players"),
              ("bullwhip", "H3b: bullwhip ratio", "Bullwhip ratio (upstream \u00f7 downstream\norder variance, average of 3 links)"))
    for ax, (col, name, ylabel) in zip(axes, panels):
        pair_panel(ax, data, groups, col, name, ylabel, effects.loc[col] if col in effects.index else None)
    pair_legend(fig, names, TIME_COLOR)
    fig.shown = (f"This chart uses {4 * sum(teams.values())} of the {len(data['participants'])} participants "
                 f"({sum(teams.values())} of {len(chains)} teams).")
    return fig

def pair_panel(ax, data, groups, col, name, ylabel, effect, digits=None, label_one=True):
    """One outcome, 120 s vs 8 s group: the matched pairs of teams (grey lines), the two averages and
    their difference. effect: estimate, se, df and p of the 8 s minus 120 s difference (or None)."""
    digits = DIGITS[col] if digits is None else digits
    pairs = data["chains"][data["chains"].condition.isin(groups.values())].pivot_table(
        index="block_id", columns="condition", values=col).dropna()
    low, high = pairs[groups[0]], pairs[groups[1]]
    for blk in pairs.index:
        ax.plot([0, 1], [low[blk], high[blk]], color=GRID, lw=1.2, zorder=1)
    for t, values in ((0, low), (1, high)):
        ax.scatter([t] * len(values), values, s=22, color=TIME_COLOR[t], alpha=0.55, linewidth=0, zorder=2)
    m0, m1 = low.mean(), high.mean()
    ax.plot([0, 1], [m0, m1], color=INK2, lw=2, zorder=3)
    for t, m in ((0, m0), (1, m1)):
        ax.plot(t, m, "o", color=TIME_COLOR[t], ms=12, mec="white", mew=2, zorder=4)
    ax.text(-0.12, m0, f"{m0:.{digits}f}", ha="right", va="center", color=INK, fontsize=11.5)
    ax.text(1.12, m1, f"{m1:.{digits}f}", ha="left", va="center", color=INK, fontsize=11.5)
    note, title = "", name
    if effect is not None:
        half = stats.t.ppf(0.975, effect["df"]) * effect["se"]
        title += (f"\nDifference: {signed(effect['estimate'], digits)}, p {fmt_p(effect['p'])}\n"
                  f"The {data['time'][1]} team was higher in {(high > low).sum()} of {len(pairs)} pairs")
        note = (f"\n\n95% interval:\n{signed(effect['estimate'] - half, digits)} to "
                f"{signed(effect['estimate'] + half, digits)}")
    difference_bracket(ax, m0, m1, digits, group_minus(data['time'][1], data['time'][0]), note)
    if col.startswith("bullwhip"):
        ax.plot([-0.6, 1.55], [1, 1], color=INK2, lw=1, ls="--", zorder=1)  # stops before the bracket text
        if label_one:
            ax.text(-0.57, 1.01, "1 = no increase\nup the chain", ha="left", va="bottom", color=INK2, fontsize=9)
    ax.set_title(title, fontsize=12)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(time_ticks(data))
    ax.set_xlim(-0.6, 2.3)
    ax.set_ylabel(ylabel, fontsize=10)


def fig_h3b_links(data):
    """H3b link by link: the bullwhip ratio is the mean of three ratios (analysis.chain_outcomes), one
    per pair of adjacent roles. One panel per ratio, 8 s + control vs 120 s + control."""
    from .analysis import LINKS
    from .factorial import two_condition_effect
    chains = data["chains"]
    cols = {f"bullwhip_{up}_{down}": (up, down) for up, down in LINKS}
    if not set(cols) <= set(chains.columns):
        return None
    groups = {t: condition_of(data, t, 0) for t in (0, 1)}
    names = {t: cell_name(data, t, 0) for t in (0, 1)}
    teams = {t: (chains.condition == groups[t]).sum() for t in (0, 1)}
    fig, axes = plt.subplots(1, 3, figsize=(SIZE[0] * 1.35, SIZE[1]))
    fig.subplots_adjust(top=0.6, bottom=0.15, left=0.06, right=0.98, wspace=0.32)
    header(fig, "H3b link by link: does a tight deadline raise the bullwhip ratio?",
           f"No Education groups only: {names[0]} vs {names[1]}, {teams[0]} teams each.\nEach ratio: order "
           "variance of the upstream role \u00f7 order variance of the adjacent downstream role. Dashed line at 1: "
           "no increase up the chain.\nSmall dots and grey lines: pairs of teams that faced the same customer "
           "demand. Large dots: averages. The bullwhip ratio (H3b) is the average of\nthese three ratios. Chosen "
           "after the results were seen; p unadjusted for three comparisons.")
    for ax, (col, (up, down)) in zip(axes, cols.items()):
        up_name, down_name = ROLE_NAME.get(up, up), ROLE_NAME.get(down, down)
        pair_panel(ax, data, groups, col, f"{up_name.capitalize()} \u00f7 {down_name}",
                   f"Order variance: {up_name} \u00f7 {down_name}",
                   two_condition_effect(chains, col, groups[1], groups[0]), digits=2, label_one=False)
        low, high = ax.get_ylim()
        ax.set_ylim(low - 0.2 * (high - low), high)  # room for the interval text under the bracket
    pair_legend(fig, names, TIME_COLOR)
    fig.shown = (f"This chart uses {4 * sum(teams.values())} of the {len(data['participants'])} participants "
                 f"({sum(teams.values())} of {len(chains)} teams).")
    return fig


def fig_h3b_chain(data):
    """The whole chain and its three links in one figure. Top: average order variance at each role,
    120 s + control vs 8 s + control (the trend up the chain). Bottom: the three panels of figure 18."""
    from .analysis import LINKS
    from .factorial import two_condition_effect
    chains = data["chains"]
    cols = {f"bullwhip_{up}_{down}": (up, down) for up, down in LINKS}
    if not set(cols) <= set(chains.columns):
        return None
    groups = {t: condition_of(data, t, 0) for t in (0, 1)}
    names = {t: cell_name(data, t, 0) for t in (0, 1)}
    teams = {t: (chains.condition == groups[t]).sum() for t in (0, 1)}
    weekly = data["weekly"][data["weekly"].chain_id.isin(chains.chain_id)]
    variance = weekly.groupby(["condition", "chain_id", "role"]).order.var(ddof=1)  # one per participant

    fig = plt.figure(figsize=(SIZE[0] * 1.35, SIZE[1] * 1.6))
    grid = fig.add_gridspec(2, 3, height_ratios=[1, 1.05], hspace=0.62, wspace=0.32,
                            top=0.9, bottom=0.1, left=0.06, right=0.965)
    fig.text(0.02, 0.98, "H3: how order variance grows up the supply chain", fontsize=16, fontweight="bold",
             color=INK, va="top")  # no subtitle: the owner asked for the title only (2026-12-04)

    top = fig.add_subplot(grid[0, :])
    x = np.arange(len(ROLES))
    for t, shift, va, dy in ((0, -0.02, "top", -9), (1, 0.02, "bottom", 9)):
        stats_ = [mean_ci(variance[groups[t]].xs(role, level="role")) for role in ROLES]
        means = [m for m, _ in stats_]
        top.errorbar(x + shift, means, yerr=[h for _, h in stats_], color=TIME_COLOR[t], lw=2.2, marker="o",
                     ms=10, mec="white", mew=2, elinewidth=1.3, capsize=0, zorder=3)
        for xi, m in zip(x, means):
            top.annotate(f"{m:.2f}", (xi + shift, m), xytext=(9 if t == 0 else -9, dy),
                         textcoords="offset points", ha="left" if t == 0 else "right", va=va, color=INK,
                         fontsize=11.5)
    top.set_xticks(x)
    top.set_xticklabels([ROLE_NAME.get(r, r).capitalize() for r in ROLES])
    top.set_xlim(-0.4, len(ROLES) - 0.6)
    top.set_ylim(0, top.get_ylim()[1])
    top.set_ylabel("Variance of weekly orders\n(cases\u00b2), average of teams", fontsize=10.5)
    top.set_title("H3a: average order variance at each role", fontsize=12)
    top.annotate("", xy=(0.98, -0.2), xytext=(0.02, -0.2), xycoords="axes fraction",
                 arrowprops=dict(arrowstyle="->", color=INK2, lw=1))
    top.text(0.5, -0.24, "Demand Signal Amplification", color=INK2, fontsize=10.5, fontstyle="italic",
             ha="center", va="top", transform=top.transAxes)

    for i, (col, (up, down)) in enumerate(cols.items()):
        ax = fig.add_subplot(grid[1, i])
        up_name, down_name = ROLE_NAME.get(up, up), ROLE_NAME.get(down, down)
        pair_panel(ax, data, groups, col, f"H3b, link {i + 1}: {up_name} ÷ {down_name}",
                   f"Order variance: {up_name} ÷ {down_name}",
                   two_condition_effect(chains, col, groups[1], groups[0]), digits=2, label_one=False)
        low, high = ax.get_ylim()
        ax.set_ylim(low - 0.2 * (high - low), high)
    pair_legend(fig, names, TIME_COLOR)
    fig.shown = (f"This chart uses {4 * sum(teams.values())} of the {len(data['participants'])} participants "
                 f"({sum(teams.values())} of {len(chains)} teams).")
    return fig


def difference_bracket(ax, m0, m1, digits, label, note=""):
    """Draw a difference as a bracket from the baseline level (x = 0) to the other group's level (x = 1)."""
    ax.plot([0.65, 1.65], [m0, m0], color=AXIS, lw=1, ls=":", zorder=1)
    ax.plot([1.7, 1.7], [m0, m1], color=INK2, lw=1.2)
    for y in (m0, m1):
        ax.plot([1.65, 1.7], [y, y], color=INK2, lw=1.2)
    ax.text(1.76, (m0 + m1) / 2, signed(m1 - m0, digits), ha="left", va="bottom", color=INK, fontsize=12,
            fontweight="bold")
    ax.text(1.76, (m0 + m1) / 2, label + note, ha="left", va="top", color=INK2, fontsize=9.5)


def group_minus(first, second) -> str:
    return f"{first} group\nminus\n{second} group"


def pair_legend(fig, names, colors):
    handles = [Line2D([], [], ls="", marker="o", ms=9, color=colors[i], mec="white", mew=1.5,
                      label=names[i]) for i in (0, 1)]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.98, 0.985), ncol=1, fontsize=10.5)


def fig_h2_control_groups(data):
    """H2 read as two groups (the owner's reading): total cost, 8 s + control vs 120 s + control.
    Left: the matched pairs (one team of each group per block, same customer demand), which is what
    the test compares. Right: the group averages and their difference. Effect and p from simple_effects.csv."""
    simple = data["simple"]
    if simple is None:
        return None
    effect = simple[(simple.effect == "T") & (simple.within == "E=0") & (simple.outcome == "total_cost")]
    planned = data["hypothesis_tests"].set_index("hypothesis")
    chains = data["chains"]
    groups = {t: condition_of(data, t, 0) for t in (0, 1)}
    names = {t: cell_name(data, t, 0) for t in (0, 1)}
    pairs = chains[chains.condition.isin(groups.values())].pivot_table(
        index="block_id", columns="condition", values="total_cost").dropna()
    low, high = pairs[groups[0]], pairs[groups[1]]
    teams = {t: (chains.condition == groups[t]).sum() for t in (0, 1)}

    fig, (left, right) = plt.subplots(1, 2, figsize=SIZE, sharey=True)
    fig.subplots_adjust(top=0.63, bottom=0.15, left=0.09, right=0.97, wspace=0.2)
    written = ""
    if "H2" in planned.index:
        written = (f"; the written plan's H2 averaged over both videos: {signed(planned.loc['H2', 'estimate'], 0)}, "
                   f"Holm p {fmt_p(planned.loc['H2', 'p_holm'])}")
    header(fig, "H2: does a tight deadline raise total cost?",
           f"No Education groups only: {names[0]} vs {names[1]}, {teams[0]} teams ({4 * teams[0]} participants) "
           "each.\nTotal cost per team: 0.5 per case in stock + 1 per case of backlog, each week, summed over the 4 "
           "players and all weeks.\nThis comparison was chosen after the results were seen" + written + ".")

    for b in pairs.index:
        left.plot([0, 1], [low[b], high[b]], color=AXIS, lw=1.2, zorder=1)
    for t, values in ((0, low), (1, high)):
        left.scatter([t] * len(values), values, s=60, color=TIME_COLOR[t], edgecolor="white", linewidth=1.5,
                     zorder=2)
    left.set_title(f"Each line: two teams with the same demand\nThe {data['time'][1]} team cost "
                   f"more in {(high > low).sum()} of {len(pairs)} pairs", fontsize=12)
    left.set_ylabel("Total cost per team (\\$)", fontsize=10.5)

    m0, m1 = low.mean(), high.mean()
    right.plot([0, 1], [m0, m1], color=AXIS, lw=1.5, zorder=1)
    for t, m in ((0, m0), (1, m1)):
        right.plot(t, m, "o", color=TIME_COLOR[t], ms=11, mec="white", mew=2, zorder=3)
        right.text(t + 0.1, m, f"{m:,.0f}", ha="left", va="center", color=INK, fontsize=11.5)
    title = "Average total cost per team"
    note = ""
    if len(effect):
        r = effect.iloc[0]
        half = stats.t.ppf(0.975, r.df) * r.se
        title += f"\nDifference: {signed(r.estimate, 0)}, p {fmt_p(r.p)}"
        note = f"\n\n95% interval:\n{signed(r.estimate - half, 0)} to {signed(r.estimate + half, 0)}"
    difference_bracket(right, m0, m1, 0, group_minus(data['time'][1], data['time'][0]), note)
    right.set_title(title, fontsize=12)
    # the calculation, inside the panel so that it survives cropping onto a slide
    right.text(0.03, 0.97, "Cost per week: \\$0.50 per case in stock\n+ \\$1 per case of backlog,\n"
               f"summed over 4 players and {int(data['weekly'].week.max())} weeks",
               transform=right.transAxes, ha="left", va="top", color=INK2, fontsize=9.5, linespacing=1.35)
    for ax in (left, right):
        ax.set_xticks([0, 1])
        ax.set_xticklabels(time_ticks(data))
    left.set_xlim(-0.4, 1.4)
    right.set_xlim(-0.4, 2.3)
    right.tick_params(axis="y", labelleft=False)
    pair_legend(fig, names, TIME_COLOR)
    fig.shown = (f"This chart uses {4 * sum(teams.values())} of the {len(data['participants'])} participants "
                 f"({sum(teams.values())} of {len(chains)} teams).")
    return fig


# Planned test for each outcome, by factor (H1-H3 for decision time, H4-H6 for education)
PLANNED = {"T": {"alpha_N": "H1 (supply line)", "total_cost": "H2", "order_variance": "H3a", "bullwhip": "H3b"},
           "E": {"alpha_N": "H4 (supply line)", "total_cost": "H5", "order_variance": "H6a", "bullwhip": "H6b"}}
DIGITS = {"alpha_N": 3, "total_cost": 0, "order_variance": 2, "bullwhip": 2}


def fig_within(data, effect):
    """Each factor's effect within each level of the other factor, next to the planned (averaged) test."""
    simple, tests, squads = data["simple"], data["hypothesis_tests"].set_index("hypothesis"), data["squads"]
    if simple is None:
        return None
    tight, adequate = data["time"][1], data["time"][0]
    if effect == "T":
        bars = [("E=0", "control\nvideo", CONTROL), ("E=1", "education\nvideo", EDUCATION)]
        title = f"Deadline effect ({tight} minus {adequate}) within each video group: H1\u2013H3"
        last = "The first two bars each compare two groups (additional analysis); the third is the planned test."
    else:
        bars = [("T=0", f"at {adequate}", EDUCATION), ("T=1", f"at {tight}", EDUCATION)]
        title = "Education effect (education minus control video) at each decision time: H4\u2013H6"
        last = "The first two bars are additional analyses; the third is the planned test. H7 = second bar minus first."
    bars.append(("planned", "averaged\n(planned)", OVERALL))
    names = list(dict.fromkeys(squads.group)) if squads is not None else []
    fig, axes = plt.subplots(1, len(PLANNED[effect]), figsize=SIZE)
    fig.subplots_adjust(top=0.62, bottom=0.17, left=0.065, right=0.99, wspace=0.34)
    header(fig, title, "Bars: estimates with 95% intervals (teams as clusters). Dots: the same estimate in squad A "
           "(filled) and squad B (open).\n" + last)
    for ax, (col, hyp) in zip(axes, PLANNED[effect].items()):
        for x, (within, label, color) in enumerate(bars):
            if within == "planned":
                r = tests.loc[hyp]
                est, se, df = r.estimate, r.se, r.df
                split = [squads[(squads.group == g) & (squads.hypothesis == hyp)].estimate.iloc[0] for g in names]
            else:
                r = simple[(simple.effect == effect) & (simple.within == within) & (simple.outcome == col)].iloc[0]
                est, se, df = r.estimate, r.se, r.df
                split = [r[f"estimate_{g.replace(' ', '_')}"] for g in names]
            half = stats.t.ppf(0.975, df) * se
            ax.bar(x, est, width=0.62, color=color, edgecolor="white", linewidth=2, zorder=2)
            ax.plot([x, x], [est - half, est + half], color=INK, lw=1.5, zorder=3)
            for i, value in enumerate(split):
                ax.plot(x + (0.13 if i else -0.13), value, "o", ms=6.5, mew=1.5, mec=INK, zorder=4,
                        color=INK if i == 0 else "white")
            ax.text(x, 1.02, signed(est, DIGITS[col]), transform=ax.get_xaxis_transform(), ha="center",
                    va="bottom", color=INK, fontsize=10)
        ax.axhline(0, color=INK, lw=1, zorder=2.5)
        ax.set_xticks(range(len(bars)))
        ax.set_xticklabels([label for _, label, _ in bars], fontsize=8.5)
        ax.set_xlim(-0.55, len(bars) - 0.45)
        ax.tick_params(axis="y", labelsize=9.5)
        ax.set_title(f"{hyp.split(' ')[0]}  {OUTCOMES[col].replace(' per team', '')}", fontsize=11, pad=22)
    if names:
        handles = [Line2D([], [], ls="", marker="o", ms=6.5, mew=1.5, mec=INK, color=INK, label=names[0]),
                   Line2D([], [], ls="", marker="o", ms=6.5, mew=1.5, mec=INK, color="white", label=names[1])]
        fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.98, 0.80), ncol=2, fontsize=10.5)
    return fig


def role_bullwhip(data) -> pd.DataFrame:
    weekly = data["weekly"][data["weekly"].chain_id.isin(data["chains"].chain_id)]
    rows = []
    for chain_id, d in weekly.groupby("chain_id"):
        demand_var = d[d.role == "retailer"].sort_values("week").customer_demand.var(ddof=1)
        for role, r in d.groupby("role"):
            rows.append(dict(condition=d.condition.iloc[0], role=role, ratio=r.order.var(ddof=1) / demand_var))
    return pd.DataFrame(rows).groupby(["condition", "role"]).ratio.mean()


def fig_bullwhip_by_role(data):
    ratio = role_bullwhip(data)
    fig, axes = plt.subplots(1, 2, figsize=SIZE, sharey=True)
    fig.subplots_adjust(top=0.66, bottom=0.17, left=0.08, right=0.97, wspace=0.12)
    header(fig, "Order swings up the supply chain",
           "Each role's order variance divided by the variance of customer demand, averaged over teams.\n"
           "Above 1: that role's orders swing more than what customers actually bought.")
    x = np.arange(len(ROLES))
    for ax, t in zip(axes, (0, 1)):
        ax.axhline(1, color=AXIS, lw=1)
        for e in (0, 1):
            ys = [ratio.get((condition_of(data, t, e), role), np.nan) for role in ROLES]
            ax.plot(x, ys, color=VIDEO_COLOR[e], lw=2, marker="o", ms=8, mec="white", mew=2)
        ax.set_title(f"{data['time'][t]} per decision ({'tight' if t else 'adequate'})", fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels([ROLE_NAME.get(r, r) for r in ROLES])
    axes[0].set_ylim(0, max(1.0, ratio.max()) * 1.15)
    axes[0].set_ylabel("Order variance \u00f7\ncustomer demand variance")
    axes[0].text(-0.1, 1.02, "1 = orders as variable as customer demand", color=INK2, fontsize=10, va="bottom")
    video_legend(fig)
    return fig


def fig_quiz(data):
    people = data["participants"]
    n_questions = sum(c.startswith("answer_q") for c in people.columns)
    fig, ax = plt.subplots(figsize=SIZE)
    fig.subplots_adjust(top=0.74, bottom=0.17, left=0.08, right=0.97)
    recall = people.recalled_seconds_correct.mean()
    header(fig, "Manipulation check: post-game quiz",
           f"Mean score on {n_questions} questions about why the game's orders swing. "
           f"Recall of the seconds per decision: {recall:.0%} correct.")
    x = np.array([0, 1])
    for e, shift in ((0, -0.13), (1, 0.13)):
        ys = [data["cell"][(t, e)]["quiz_score_mean"] for t in (0, 1)]
        ax.bar(x + shift, ys, width=0.26, color=VIDEO_COLOR[e], edgecolor="white", linewidth=2,
               label=VIDEO_NAME[e])
        for xi, yv in zip(x + shift, ys):
            ax.text(xi, yv + 0.04, f"{yv:.2f}", ha="center", va="bottom", color=INK, fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(time_ticks(data))
    ax.set_ylim(0, n_questions + 0.3)
    ax.set_yticks(range(n_questions + 1))
    ax.set_ylabel(f"Quiz score (out of {n_questions})")
    ax.set_xlim(-0.6, 1.6)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.12), ncol=2, fontsize=11)
    return fig
