from pathlib import Path

import numpy as np
import pandas as pd

from beergame.analysis import analyze, chain_outcomes, role_fits, sign_flip_p
from beergame.runner import run_experiment

FIXTURE = Path(__file__).parent / "fixtures" / "exp14_c3m001_A.csv"


def fixture_weekly():
    w = pd.read_csv(FIXTURE).assign(chain_id="x", block_id="b", condition="A")
    w = w.sort_values(["chain_id", "role", "week"]).reset_index(drop=True)
    w["net_inventory_previous"] = w.groupby(["chain_id", "role"]).net_inventory.shift(1).fillna(12).astype(int)
    return w


def test_matches_old_experiment_14_and_16_published_values():
    weekly = fixture_weekly()
    fits = role_fits(weekly, 22)
    chains = pd.DataFrame([dict(chain_id="x", block_id="b", condition="A", status="complete")])
    row = chain_outcomes(chains, weekly, fits).iloc[0]
    # Experiment 14 reports/tables/CHAIN_VALUES.csv, block c3m001 arm A
    assert row.total_cost == 592.0 and row.holding_cost == 577.0 and row.backlog_cost == 15
    assert np.isclose(row.order_variance, 16.70878623188406)
    assert np.isclose(row.bullwhip, 2.320314465408805)
    # Experiment 16 analysis/tables/model_role_estimates.csv, first 22 weeks
    ols = fits[fits.method == "ols"].set_index("role").G
    tobit = fits[fits.method == "tobit"].set_index("role").G
    assert np.isclose(ols["retailer"], 0.2494909057649246)
    assert np.isclose(ols["factory"], 0.03698063627167278)
    assert np.isclose(tobit["retailer"], 0.26526956887115827, atol=1e-5)
    assert np.isclose(tobit["wholesaler"], 0.18273308112149123, atol=1e-5)


def test_sign_flip_p():
    assert sign_flip_p(np.array([1.0] * 10)) == 2 / 1024
    assert sign_flip_p(np.zeros(5)) == 1.0


def test_mock_experiment_has_zero_treatment_differences(small_config):
    run_experiment(small_config, live=False, log=lambda *a: None)
    out = analyze(small_config, live=False)
    comparisons = pd.read_csv(out / "comparisons.csv")
    costs = comparisons[comparisons.outcome.isin(["total_cost", "bullwhip"])]
    assert (costs.n_blocks == 2).all()
    # 6 weeks is too short for the 6-parameter G regression: G is left blank, never invented.
    assert (comparisons[comparisons.outcome.str.startswith("G_")].n_blocks == 0).all()
    assert np.allclose(comparisons.mean_difference.dropna(), 0)
    assert "SYNTHETIC" in (out / "SUMMARY.md").read_text()
