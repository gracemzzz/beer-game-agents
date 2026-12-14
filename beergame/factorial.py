"""Hypothesis tests H1-H7 for the 2 x 2 design (human_study/HYPOTHESES.md). No API calls.

Factors, set per condition in config.json ("factors": {"T": 0/1, "E": 0/1}):
  T = 1 tight (short) decision time, 0 adequate;  E = 1 education video, 0 control video.

Model, effect-coded (T, E in {-1/2, +1/2}), with block fixed effects:
  y = b0 + bT*T + bE*E + bTE*T*E + block + error
  bT  = tight minus adequate, averaged over videos
  bE  = education minus control video, averaged over decision times
  bTE = education effect under tight time minus education effect under adequate time

Pipeline underweighting (H1, H4, H7) follows Croson & Donohue (2006): each participant's
inventory weight alpha_I and supply-line weight alpha_N from their Eq. 6 regression
(analysis.py). As C&D compared their two studies on the individual alpha_I and alpha_N
(footnote 7, p. 332), each hypothesis is tested on both weights:
  alpha_N (supply-line weight): the hypothesis's own test. More underweighting = alpha_N higher
      (closer to zero: a case on order cuts the next order less). H1 predicts bT > 0, H4 bE < 0.
  alpha_I (inventory weight): companion test, no direction predicted. It shows whether a change
      is specific to the supply line.
Within each condition, C&D's sign test counts participants with alpha_N > alpha_I.
One row per participant; standard errors clustered by chain (CR1), t tests on (chains - 1)
degrees of freedom. Robustness: the same model on chain means; and, for Claude Code subagent
runs (one agent plays several participants), standard errors clustered by agent, t on
(agents - 1) degrees of freedom. Chain-level outcomes (H2, H3, H5, H6, H7 on cost): one row per
chain, ordinary standard errors. All tests two-sided; Holm correction within each family.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

EFFECT_LABEL = {
    "T": "tight - adequate time (averaged over videos)",
    "E": "education - control video (averaged over decision times)",
    "TE": "education effect at tight time - education effect at adequate time",
}

# id, family, outcome, level, effect, predicted sign (0 = no direction predicted)
HYPOTHESES = [
    ("H1 (supply line)", "primary", "alpha_N", "participant", "T", +1),
    ("H4 (supply line)", "primary", "alpha_N", "participant", "E", -1),
    ("H2", "secondary", "total_cost", "chain", "T", +1),
    ("H3a", "secondary", "order_variance", "chain", "T", +1),
    ("H3b", "secondary", "bullwhip", "chain", "T", +1),
    ("H5", "secondary", "total_cost", "chain", "E", -1),
    ("H6a", "secondary", "order_variance", "chain", "E", -1),
    ("H6b", "secondary", "bullwhip", "chain", "E", -1),
    ("H7 (supply line)", "moderation", "alpha_N", "participant", "TE", 0),
    ("H7 (cost)", "moderation", "total_cost", "chain", "TE", 0),
    ("H1 (inventory)", "inventory weight", "alpha_I", "participant", "T", 0),
    ("H4 (inventory)", "inventory weight", "alpha_I", "participant", "E", 0),
    ("H7 (inventory)", "inventory weight", "alpha_I", "participant", "TE", 0),
]
FAMILIES = ["primary", "secondary", "moderation", "inventory weight"]  # Holm within each
WEIGHT_TESTS = [(name, outcome, effect, sign) for name, family, outcome, level, effect, sign in HYPOTHESES
                if outcome.startswith("alpha_")]
# Sensitivity and robustness rows: reported, not part of the Holm families.
SENSITIVITY = ([(f"{name} Tobit", "sensitivity", f"{outcome}_tobit", "participant", effect, sign)
                for name, outcome, effect, sign in WEIGHT_TESTS]
               + [(f"{name} chain means", "robustness", outcome, "chain", effect, sign)
                  for name, outcome, effect, sign in WEIGHT_TESTS])
# Subagent runs only: one agent plays several participants, so cluster participant-level weights by agent.
AGENT_CLUSTERED = [(f"{name} agent-clustered", "robustness", outcome, "participant_by_agent", effect, sign)
                   for name, outcome, effect, sign in WEIGHT_TESTS]
CELL_OUTCOMES = ["alpha_N", "alpha_I", "alpha_N_tobit", "alpha_I_tobit", "total_cost", "order_variance",
                 "bullwhip", "zero_order_share"]


def ols(y: np.ndarray, x: np.ndarray, clusters=None):
    """Coefficients, standard errors and degrees of freedom. CR1 cluster-robust if clusters given."""
    n, k = x.shape
    xtx_inv = np.linalg.pinv(x.T @ x)
    beta = xtx_inv @ x.T @ y
    resid = y - x @ beta
    if clusters is None:
        df = n - k
        variance = (resid @ resid / df) * xtx_inv if df > 0 else np.full((k, k), np.nan)
    else:
        groups = pd.unique(np.asarray(clusters))
        g = len(groups)
        meat = np.zeros((k, k))
        for group in groups:
            mask = np.asarray(clusters) == group
            score = x[mask].T @ resid[mask]
            meat += np.outer(score, score)
        df = g - 1
        scale = g / (g - 1) * (n - 1) / (n - k) if g > 1 and n > k else np.nan
        variance = scale * xtx_inv @ meat @ xtx_inv
    return beta, np.sqrt(np.clip(np.diag(variance), 0, None)), df


def design(data: pd.DataFrame, factors: dict):
    """Intercept, T, E, T x E (effect-coded) and block dummies (first block dropped)."""
    t = data.condition.map(lambda c: factors[c]["T"]).to_numpy(float) - 0.5
    e = data.condition.map(lambda c: factors[c]["E"]).to_numpy(float) - 0.5
    blocks = sorted(data.block_id.unique())
    columns = [np.ones(len(data)), t, e, t * e] + [(data.block_id == b).to_numpy(float) for b in blocks[1:]]
    return np.column_stack(columns)


def holm(p_values: list) -> list:
    """Holm-adjusted p-values (NaNs stay NaN and are not counted)."""
    indexed = [(p, i) for i, p in enumerate(p_values) if p is not None and not math.isnan(p)]
    adjusted = [np.nan] * len(p_values)
    running = 0.0
    m = len(indexed)
    for rank, (p, i) in enumerate(sorted(indexed)):
        running = max(running, min(1.0, (m - rank) * p))
        adjusted[i] = running
    return adjusted


def test_row(spec, data: pd.DataFrame, factors: dict, cluster=None) -> dict:
    """cluster: column name to cluster standard errors by (None = ordinary OLS standard errors)."""
    from scipy import stats
    name, family, outcome, level, effect, predicted = spec
    d = data.dropna(subset=[outcome]) if outcome in data else data.iloc[0:0]
    row = dict(hypothesis=name, family=family, outcome=outcome, level=level, effect=effect,
               effect_definition=EFFECT_LABEL[effect], predicted_sign={1: "+", -1: "-", 0: "any"}[predicted],
               n_rows=len(d), n_chains=d.chain_id.nunique() if len(d) else 0)
    if len(d) == 0 or d.condition.nunique() < 4:
        return dict(row, estimate=np.nan, se=np.nan, df=np.nan, t=np.nan, p=np.nan, direction_as_predicted=None)
    y = d[outcome].to_numpy(float)
    beta, se, df = ols(y, design(d, factors), d[cluster].to_numpy() if cluster else None)
    j = {"T": 1, "E": 2, "TE": 3}[effect]
    estimate, error = beta[j], se[j]
    tolerance = 1e-9 * max(1.0, float(np.abs(y).max()))  # below this is floating-point noise
    if abs(estimate) <= tolerance:
        estimate = 0.0
    if error > tolerance and df > 0:
        t = estimate / error
        p = float(2 * stats.t.sf(abs(t), df))
    else:
        error, t, p = (0.0 if error <= tolerance else error), np.nan, np.nan
    matches = None if predicted == 0 or estimate == 0.0 else bool(np.sign(estimate) == predicted)
    return dict(row, estimate=estimate, se=error, df=df, t=t, p=p, direction_as_predicted=matches)


def person_weights(fits: pd.DataFrame) -> pd.DataFrame:
    """One row per participant: alpha_I, alpha_N (OLS) and alpha_I_tobit, alpha_N_tobit."""
    columns = ["chain_id", "role", "alpha_I", "alpha_N"]
    ok = fits[fits.fit_ok] if len(fits) else pd.DataFrame(columns=columns + ["method"])
    ols = ok[ok.method == "ols"][columns]
    tobit = ok[ok.method == "tobit"][columns].rename(columns={"alpha_I": "alpha_I_tobit",
                                                             "alpha_N": "alpha_N_tobit"})
    return ols.merge(tobit, on=["chain_id", "role"], how="outer")


def sign_test(person: pd.DataFrame) -> dict:
    """Croson & Donohue's sign test: how many participants have alpha_N > alpha_I (underweight the
    supply line), against the 50% expected if the two weights were equal. Two-sided; ties dropped."""
    from scipy import stats
    d = person.dropna(subset=["alpha_N", "alpha_I"])
    under, over = int((d.alpha_N > d.alpha_I).sum()), int((d.alpha_N < d.alpha_I).sum())
    p = stats.binomtest(under, under + over, 0.5).pvalue if under + over else np.nan
    return dict(participants_fitted=len(d), underweighting_n=under,
                underweighting_share=under / len(d) if len(d) else np.nan, sign_test_p=p)


def participant_table(table: pd.DataFrame, fits: pd.DataFrame, people=None):
    """Return (complete chains, one row per participant with weights and condition, whether agents are known)."""
    chains = table[table.status == "complete"].copy()
    person = person_weights(fits).merge(chains[["chain_id", "block_id", "condition"]], on="chain_id")
    has_agents = people is not None and len(people) and "agent" in people and people.agent.notna().all()
    if has_agents:
        person = person.merge(people[["chain_id", "role", "agent"]], on=["chain_id", "role"], how="left")
    return chains, person, bool(has_agents)


def run(config: dict, table: pd.DataFrame, fits: pd.DataFrame, people=None):
    """Return (hypothesis tests, cell means). table = chain outcomes, fits = per-role regression fits."""
    factors = {name: c["factors"] for name, c in config["conditions"].items()}
    chains, person, has_agents = participant_table(table, fits, people)
    specs = HYPOTHESES + SENSITIVITY + (AGENT_CLUSTERED if has_agents else [])
    rows = []
    for spec in specs:
        level = spec[3]
        data = chains if level == "chain" else person
        cluster = {"participant": "chain_id", "participant_by_agent": "agent"}.get(level)
        rows.append(test_row(spec, data, factors, cluster=cluster))
    tests = pd.DataFrame(rows)
    tests["p_holm"] = np.nan
    for family in FAMILIES:
        mask = tests.family == family
        tests.loc[mask, "p_holm"] = holm(tests.loc[mask, "p"].tolist())

    cell_rows = []
    for name, condition in config["conditions"].items():
        c = chains[chains.condition == name]
        p = person[person.condition == name]
        cell = dict(condition=name, label=condition.get("label", name), T=factors[name]["T"],
                    E=factors[name]["E"], chains=len(c), **sign_test(p))
        for outcome in CELL_OUTCOMES:
            source = p if outcome.startswith("alpha_") else c
            cell[outcome] = source[outcome].mean() if outcome in source and len(source) else np.nan
        if people is not None and len(people):
            q = people[people.condition == name]
            cell["quiz_score_mean"] = q.quiz_score.mean()
            cell["recalled_seconds_correct_share"] = q.recalled_seconds_correct.astype(float).mean()
        cell_rows.append(cell)
    cells = pd.DataFrame(cell_rows)
    cells.attrs["overall_sign_test"] = sign_test(person)
    return tests, cells


SIMPLE_OUTCOMES = {"alpha_N": "participant", "alpha_I": "participant", "total_cost": "chain",
                   "order_variance": "chain", "bullwhip": "chain"}


def two_condition_effect(data: pd.DataFrame, outcome: str, first: str, second: str, cluster=None) -> dict:
    """first minus second, using only those two conditions: outcome = b0 + b1*[first] + block + error.
    cluster: column to cluster standard errors by (None = ordinary OLS standard errors)."""
    from scipy import stats
    d = data[data.condition.isin([first, second])].dropna(subset=[outcome]) if outcome in data else data.iloc[0:0]
    if len(d) == 0 or d.condition.nunique() < 2:
        return dict(estimate=np.nan, se=np.nan, df=np.nan, p=np.nan, n_rows=len(d))
    blocks = sorted(d.block_id.unique())
    x = np.column_stack([np.ones(len(d)), (d.condition == first).to_numpy(float)]
                        + [(d.block_id == b).to_numpy(float) for b in blocks[1:]])
    y = d[outcome].to_numpy(float)
    beta, se, df = ols(y, x, d[cluster].to_numpy() if cluster else None)
    tolerance = 1e-9 * max(1.0, float(np.abs(y).max()))  # below this is floating-point noise
    estimate = 0.0 if abs(beta[1]) <= tolerance else beta[1]
    p = float(2 * stats.t.sf(abs(estimate / se[1]), df)) if se[1] > tolerance and df > 0 else np.nan
    return dict(estimate=estimate, se=se[1], df=df, p=p, n_rows=len(d))


def dummy_coded_model(data: pd.DataFrame, outcome: str, factors: dict, cluster=None) -> dict:
    """outcome = a + b*T + c*E + d*(T x E) + block + error with T and E coded 0/1, so that
    b = the time effect without education, c = the education effect at adequate time and
    d = the interaction (the same d as the effect-coded model in test_row).
    Returns {"b" | "c" | "d": dict(estimate, se, df, p)}."""
    from scipy import stats
    d = data.dropna(subset=[outcome])
    t = d.condition.map(lambda c: factors[c]["T"]).to_numpy(float)
    e = d.condition.map(lambda c: factors[c]["E"]).to_numpy(float)
    blocks = sorted(d.block_id.unique())
    x = np.column_stack([np.ones(len(d)), t, e, t * e] + [(d.block_id == b).to_numpy(float) for b in blocks[1:]])
    beta, se, df = ols(d[outcome].to_numpy(float), x, d[cluster].to_numpy() if cluster else None)
    return {name: dict(estimate=beta[j], se=se[j], df=df, p=2 * stats.t.sf(abs(beta[j] / se[j]), df))
            for j, name in ((1, "b"), (2, "c"), (3, "d"))}


def simple_effects(config: dict, table: pd.DataFrame, fits: pd.DataFrame, people=None, groups=None) -> pd.DataFrame:
    """Additional analysis, not one of the planned tests: each factor's effect within each level of the
    other, e.g. 8 s + control minus 120 s + control. Same models as the planned tests, restricted to the
    two conditions compared: participant-level weights clustered by chain, chain outcomes by OLS, block
    fixed effects. p-values are not adjusted. groups = {name: blocks} adds an estimate within each group."""
    factors = {name: c["factors"] for name, c in config["conditions"].items()}
    chains, person, has_agents = participant_table(table, fits, people)
    by_cell = {(f["T"], f["E"]): name for name, f in factors.items()}
    rows = []
    for effect, other in (("T", "E"), ("E", "T")):
        for level in (0, 1):
            cell = (lambda on: (on, level)) if effect == "T" else (lambda on: (level, on))
            first, second = by_cell[cell(1)], by_cell[cell(0)]
            for outcome, unit in SIMPLE_OUTCOMES.items():
                data = person if unit == "participant" else chains
                cluster = "chain_id" if unit == "participant" else None
                row = dict(effect=effect, within=f"{other}={level}", first=first, second=second,
                           comparison=f"{config['conditions'][first].get('label', first)} minus "
                                      f"{config['conditions'][second].get('label', second)}",
                           outcome=outcome, level=unit, **two_condition_effect(data, outcome, first, second, cluster))
                if unit == "participant" and has_agents:
                    row["p_agent_clustered"] = two_condition_effect(data, outcome, first, second, "agent")["p"]
                for name, blocks in (groups or {}).items():
                    subset = data[data.block_id.isin(blocks)]
                    row[f"estimate_{name.replace(' ', '_')}"] = two_condition_effect(subset, outcome, first, second)["estimate"]
                rows.append(row)
    return pd.DataFrame(rows)


def by_block_group(config: dict, table: pd.DataFrame, fits: pd.DataFrame, groups: dict) -> pd.DataFrame:
    """H1-H7 estimated separately within each group of blocks (e.g. the subagent squads A and B,
    which were played by entirely separate agents, so each group is an independent replication)."""
    rows = []
    for name, blocks in groups.items():
        tests, _ = run(config, table[table.block_id.isin(blocks)], fits[fits.chain_id.str[:3].isin(blocks)])
        tests = tests[tests.family.isin(FAMILIES)]
        rows += [dict(group=name, blocks=len(blocks), hypothesis=r.hypothesis, outcome=r.outcome, effect=r.effect,
                      estimate=r.estimate, se=r.se, p=r.p) for r in tests.itertuples()]
    return pd.DataFrame(rows)


def markdown(config: dict, live: bool, tests: pd.DataFrame, cells: pd.DataFrame, groups=None, simple=None) -> str:
    from .analysis import _md_table
    note = ("SYNTHETIC MOCK DATA: every effect should be exactly 0." if not live else
            "AI role-play by the configured model, not human data.")
    shown = tests[["hypothesis", "family", "outcome", "level", "effect", "predicted_sign", "estimate", "se",
                   "df", "p", "p_holm", "direction_as_predicted", "n_rows", "n_chains"]]
    labels = "; ".join(f"{k} = {v.get('label', k)}" for k, v in config["conditions"].items())
    overall = cells.attrs.get("overall_sign_test") or sign_test(pd.DataFrame(columns=["alpha_N", "alpha_I"]))
    return "\n".join([
        "## Hypothesis tests (2 x 2)", "", f"> {note}", "",
        "Effects (two-sided tests): " + "; ".join(f"**{k}** = {v}" for k, v in EFFECT_LABEL.items()) + ".",
        "Pipeline underweighting follows Croson & Donohue (2006): alpha_N = supply-line weight, alpha_I = "
        "inventory weight from each participant's Eq. 6 regression; underweighting means alpha_N > alpha_I. "
        "Participant-level weights: chain-clustered standard errors, t on chains - 1 df. Chain-level outcomes: "
        "OLS with block fixed effects. p_holm is Holm-adjusted within the primary, secondary, moderation and "
        "inventory-weight families; sensitivity and robustness rows are not adjusted.", "", _md_table(shown), "",
        "## Supply-line underweighting (Croson & Donohue sign test)", "",
        f"All conditions: {overall['underweighting_n']} of {overall['participants_fitted']} participants have "
        f"alpha_N > alpha_I; two-sided sign test p = {overall['sign_test_p']:.3g}. Per condition: see the "
        "underweighting columns of the cell means.", "",
        "## Cell means", "", labels, "", _md_table(cells), "",
    ] + ([] if groups is None or not len(groups) else [
        "## Replication across independent agent sets", "",
        "Each H1-H7 estimate computed separately within each squad's blocks. The two squads of a "
        "condition were played by entirely separate agents.", "",
        _md_table(groups.pivot_table(index=["hypothesis", "outcome", "effect"], columns="group",
                                     values="estimate", sort=False).reset_index()), ""])
    ) + ("" if simple is None or not len(simple) else "\n".join([
        "## Additional analysis: effects within each group", "",
        "Not one of the planned tests. Each row compares two conditions only (first minus second), e.g. the "
        "deadline effect among control-video teams. Same models as above, restricted to those two conditions; "
        "p-values are not adjusted for multiple comparisons.", "",
        _md_table(simple.drop(columns=["effect", "within", "first", "second"])), ""]))
