"""Turn saved chains into tables. No API calls.

Outcomes per chain (definitions follow the old repo's Experiments 14 and 16):

  holding_cost     sum over roles and weeks of 0.5 x inventory
  backlog_cost     sum over roles and weeks of 1 x backlog
  total_cost       holding_cost + backlog_cost
  order_variance   sample variance (n-1) of each role's weekly orders, averaged over the 4 roles
  bullwhip         each role's order variance / variance of customer demand, averaged over roles
  zero_order_share share of the chain's weekly role orders that are 0
  G_ols            pipeline underweighting gap, Croson & Donohue (2006) Eq. 6, per role then averaged:
                     order_t = a + bI*net_inventory_{t-1} + bD*demand_t + bA*received_t
                               + bP*supply_line_t + bT*week + error
                     G = bP - bI. G > 0: orders react less to a case on order than to a case in stock.
  G_tobit          same equation fitted as a zero-censored normal (Tobit) model; sensitivity check.

Statistical unit: a block (matched demand path). Conditions are compared within blocks;
roles and weeks are repeated measurements, not independent samples.
"""
from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from .config import chain_list
from .engine import ROLES
from .runner import read_jsonl, runs_dir

OUTCOMES = ["total_cost", "holding_cost", "backlog_cost", "order_variance", "bullwhip",
            "zero_order_share", "G_ols", "G_tobit"]
PREDICTORS = ["net_inventory_previous", "demand", "received", "supply_line", "week"]


# ------------------------------------------------------------------ loading ----

def load_runs(config: dict, live: bool):
    """Return (chains DataFrame with status of every planned chain, weekly DataFrame of complete chains)."""
    folder = runs_dir(config, live)
    chain_rows, week_rows = [], []
    for chain in chain_list(config):
        path = folder / chain["chain_id"]
        info = json.loads((path / "chain.json").read_text()) if (path / "chain.json").exists() else {}
        status = info.get("status", "not started")
        chain_rows.append(dict(chain, status=status, completed_weeks=info.get("completed_weeks", 0),
                               api_cost_usd=info.get("cost_usd", 0.0), quiz_score=info.get("quiz_score"),
                               recalled_seconds=info.get("recalled_seconds"),
                               synthetic=info.get("synthetic", not live)))
        if status != "complete":
            continue
        for turn in read_jsonl(path / "turns.jsonl"):
            if turn["kind"] != "week":
                continue
            for state, order in zip(turn["states"], turn["orders"]):
                row = {k: v for k, v in state.items() if k != "shared_inventory"}
                week_rows.append(dict(row, order=order, customer_demand=turn["customer_demand"],
                                      chain_id=chain["chain_id"], block_id=chain["block_id"],
                                      condition=chain["condition"]))
    chains = pd.DataFrame(chain_rows)
    weekly = pd.DataFrame(week_rows)
    if len(weekly):
        weekly = weekly.sort_values(["chain_id", "role", "week"]).reset_index(drop=True)
        weekly["net_inventory_previous"] = (weekly.groupby(["chain_id", "role"]).net_inventory
                                            .shift(1).fillna(12).astype(int))
    return chains, weekly


# ------------------------------------------------------------- regressions ----

def fit_ols(d: pd.DataFrame) -> dict:
    x = np.column_stack([np.ones(len(d)), d[PREDICTORS].to_numpy(float)])
    y = d.order.to_numpy(float)
    coef, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank < x.shape[1] or len(y) <= x.shape[1]:  # need full rank and residual degrees of freedom
        return dict(b_inventory=np.nan, b_pipeline=np.nan, G=np.nan, fit_ok=False)
    b_inventory, b_pipeline = coef[1], coef[4]
    return dict(b_inventory=b_inventory, b_pipeline=b_pipeline, G=b_pipeline - b_inventory, fit_ok=True)


def fit_tobit(d: pd.DataFrame) -> dict:
    """Zero-censored normal regression (ported from the old repo's Experiment 16)."""
    from scipy import optimize, special
    raw = d[PREDICTORS].to_numpy(float)
    scale = raw.std(0)
    scale[scale < 1e-12] = 1
    x = np.column_stack([np.ones(len(d)), (raw - raw.mean(0)) / scale])
    y = d.order.to_numpy(float)
    if np.linalg.matrix_rank(x) < x.shape[1] or (y > 0).sum() < x.shape[1] + 1:
        return dict(b_inventory=np.nan, b_pipeline=np.nan, G=np.nan, fit_ok=False)
    ys = max(y.std(), 1)
    y = y / ys
    b = np.linalg.lstsq(x, y, rcond=None)[0]
    sigma = max(np.std(y - x @ b), 1e-4)
    positive = y > 0

    def objective(params):  # parameters: theta = beta/sigma, tau = 1/sigma
        theta, tau = params[:-1], params[-1]
        r = tau * y[positive] - x[positive] @ theta
        z = -x[~positive] @ theta
        logcdf = special.log_ndtr(z)
        mills = np.exp(-0.5 * z * z - 0.5 * np.log(2 * np.pi) - logcdf)
        value = -positive.sum() * np.log(tau) + 0.5 * r @ r - logcdf.sum()
        gradient = np.r_[-x[positive].T @ r + x[~positive].T @ mills, -positive.sum() / tau + y[positive] @ r]
        return value, gradient

    fit = optimize.minimize(objective, np.r_[b / sigma, 1 / sigma], jac=True, method="L-BFGS-B",
                            bounds=[(None, None)] * x.shape[1] + [(1e-8, None)],
                            options={"maxiter": 3000, "ftol": 1e-13, "gtol": 1e-7})
    tau = fit.x[-1]
    b_inventory = ys * fit.x[1] / (scale[0] * tau)
    b_pipeline = ys * fit.x[4] / (scale[3] * tau)
    return dict(b_inventory=b_inventory, b_pipeline=b_pipeline, G=b_pipeline - b_inventory,
                fit_ok=bool(fit.success))


def role_fits(weekly: pd.DataFrame, fit_weeks: int) -> pd.DataFrame:
    rows = []
    window = weekly[weekly.week <= fit_weeks]
    for (chain_id, role), d in window.groupby(["chain_id", "role"], sort=False):
        for method, fitter in (("ols", fit_ols), ("tobit", fit_tobit)):
            rows.append(dict(chain_id=chain_id, role=role, method=method, weeks_used=len(d),
                             zero_orders=int((d.order == 0).sum()), **fitter(d)))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------- outcomes ----

def chain_outcomes(chains: pd.DataFrame, weekly: pd.DataFrame, fits: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for chain_id, d in weekly.groupby("chain_id", sort=False):
        demand = d[d.role == "retailer"].sort_values("week").customer_demand
        demand_var = demand.var(ddof=1)
        role_var = d.groupby("role").order.var(ddof=1)
        row = dict(chain_id=chain_id,
                   holding_cost=0.5 * d.inventory.sum(), backlog_cost=float(d.backlog.sum()),
                   order_variance=role_var.mean(),
                   bullwhip=(role_var / demand_var).mean() if demand_var > 0 else np.nan,
                   customer_demand_variance=demand_var,
                   zero_order_share=(d.order == 0).mean())
        row["total_cost"] = row["holding_cost"] + row["backlog_cost"]
        for method in ("ols", "tobit"):
            f = fits[(fits.chain_id == chain_id) & (fits.method == method) & fits.fit_ok]
            row[f"G_{method}"] = f.G.mean() if len(f) else np.nan
            row[f"b_inventory_{method}"] = f.b_inventory.mean() if len(f) else np.nan
            row[f"b_pipeline_{method}"] = f.b_pipeline.mean() if len(f) else np.nan
            row[f"roles_fitted_{method}"] = len(f)
        rows.append(row)
    outcomes = pd.DataFrame(rows)
    return chains.merge(outcomes, on="chain_id", how="left") if len(outcomes) else chains


def condition_summary(table: pd.DataFrame, conditions: dict) -> pd.DataFrame:
    rows = []
    for name, condition in conditions.items():
        d = table[(table.condition == name) & (table.status == "complete")]
        for outcome in OUTCOMES:
            values = d[outcome].dropna() if outcome in d else pd.Series(dtype=float)
            rows.append(dict(condition=name, label=condition.get("label", name), outcome=outcome,
                             n_chains=len(values), mean=values.mean() if len(values) else np.nan,
                             sd=values.std(ddof=1) if len(values) > 1 else np.nan))
    return pd.DataFrame(rows)


def sign_flip_p(diffs: np.ndarray, draws: int = 100_000) -> float:
    """Exact two-sided paired sign-flip (randomization) p-value; Monte Carlo above 16 pairs."""
    n = len(diffs)
    if n == 0:
        return np.nan
    observed = abs(diffs.mean())
    if n <= 16:
        signs = np.array(list(itertools.product([1, -1], repeat=n)))
    else:
        signs = np.random.default_rng(0).choice([1, -1], size=(draws, n))
    return float(np.mean(np.abs((signs * diffs).mean(1)) >= observed - 1e-12))


def compare(table: pd.DataFrame, pairs: list) -> pd.DataFrame:
    from scipy import stats
    rows = []
    done = table[table.status == "complete"]
    for first, second in pairs:
        a = done[done.condition == first].set_index("block_id")
        b = done[done.condition == second].set_index("block_id")
        blocks = sorted(set(a.index) & set(b.index))
        for outcome in OUTCOMES:
            if outcome not in done:
                continue
            diffs = (a.loc[blocks, outcome] - b.loc[blocks, outcome]).dropna().to_numpy(float)
            n = len(diffs)
            mean = diffs.mean() if n else np.nan
            half = stats.t.ppf(0.975, n - 1) * diffs.std(ddof=1) / math.sqrt(n) if n > 1 else np.nan
            rows.append(dict(comparison=f"{first} - {second}", outcome=outcome, n_blocks=n,
                             mean_difference=mean, ci95_low=mean - half, ci95_high=mean + half,
                             sign_flip_p=sign_flip_p(diffs)))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ writing ----

def analyze(config: dict, live: bool) -> Path:
    chains, weekly = load_runs(config, live)
    out = Path(config["experiment_dir"]) / ("results" if live else "results_mock")
    out.mkdir(exist_ok=True)
    if len(weekly) == 0:
        chains.to_csv(out / "chains.csv", index=False)
        (out / "SUMMARY.md").write_text("# Results\n\nNo complete chains yet.\n", encoding="utf-8")
        return out
    fits = role_fits(weekly, config["analysis"]["fit_weeks"])
    table = chain_outcomes(chains, weekly, fits)
    summary = condition_summary(table, config["conditions"])
    comparisons = compare(table, config["analysis"]["comparisons"])
    weekly.to_csv(out / "weekly.csv", index=False)
    fits.to_csv(out / "role_fits.csv", index=False)
    table.to_csv(out / "chains.csv", index=False)
    summary.to_csv(out / "conditions.csv", index=False)
    comparisons.to_csv(out / "comparisons.csv", index=False)
    (out / "SUMMARY.md").write_text(summary_markdown(config, live, table, summary, comparisons),
                                    encoding="utf-8")
    return out


def _md_table(df: pd.DataFrame) -> str:
    def cell(v):
        if isinstance(v, float):
            return "" if math.isnan(v) else f"{v:.4g}"
        return str(v)
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def summary_markdown(config, live, table, summary, comparisons) -> str:
    parts = [f"# Results: {config.get('title', Path(config['experiment_dir']).name)}", ""]
    if not live:
        parts += ["> **SYNTHETIC MOCK DATA.** Produced by the offline rule-based mock agent to test the "
                  "pipeline. Not research evidence. Mock comparisons should be exactly zero.", ""]
    status = table.groupby(["condition", "status"]).size().unstack(fill_value=0).reset_index()
    parts += ["## Chains", "", _md_table(status), "",
              f"Model: `{config['agent']['model']}` ({config['agent']['provider']})" if live else
              "Model: mock agent", f"Weeks per chain: {config['weeks']}. Memory: {config['memory']}. "
              f"Regression window: weeks 1-{config['analysis']['fit_weeks']}.", ""]
    wide = summary.pivot(index="outcome", columns="condition", values="mean").reindex(OUTCOMES).reset_index()
    labels = "; ".join(f"{k} = {v.get('label', k)}" for k, v in config["conditions"].items())
    parts += ["## Condition means (mean over complete chains)", "", labels, "", _md_table(wide), ""]
    if len(comparisons):
        parts += ["## Matched-block comparisons", "",
                  "Difference = first condition minus second, within the same block (same demand path). "
                  "95% CI from the paired t distribution; p from an exact sign-flip test over blocks. "
                  "p-values are not adjusted for multiple comparisons.", "", _md_table(comparisons), ""]
    parts += ["## Definitions", "", "See the docstring at the top of `beergame/analysis.py`.", ""]
    return "\n".join(parts)
