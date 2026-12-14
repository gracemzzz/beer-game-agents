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
    assert np.isclose(row.bullwhip_vs_demand, 2.320314465408805)
    # Bullwhip as in Croson & Donohue (2006): upstream / adjacent downstream order variance, mean of 3 links
    var = weekly.groupby("role").order.var(ddof=1)
    expected = np.mean([var.wholesaler / var.retailer, var.distributor / var.wholesaler, var.factory / var.distributor])
    assert np.isclose(row.bullwhip, expected) and not np.isclose(row.bullwhip, row.bullwhip_vs_demand)
    assert np.isclose(row.bullwhip_wholesaler_retailer, var.wholesaler / var.retailer)
    assert np.isclose(row.bullwhip_factory_distributor, var.factory / var.distributor)
    # Experiment 16 analysis/tables/model_role_estimates.csv, first 22 weeks (b_inventory, b_pipeline)
    ols = fits[fits.method == "ols"].set_index("role")
    tobit = fits[fits.method == "tobit"].set_index("role")
    assert np.isclose(ols.alpha_I["retailer"], -0.70882023086365042)
    assert np.isclose(ols.alpha_N["retailer"], -0.45932932509872582)
    assert np.isclose(ols.alpha_I["factory"], 0.05178959783708780)
    assert np.isclose(ols.alpha_N["factory"], 0.08877023410876060)
    assert np.isclose(tobit.alpha_I["retailer"], -0.76677375549092652, atol=1e-5)
    assert np.isclose(tobit.alpha_N["wholesaler"], -0.59329953897387389, atol=1e-5)
    # Underweighting (Croson & Donohue p. 330): alpha_N > alpha_I in all four roles here
    assert ols.underweights.all() and row.underweighting_share == 1.0
    assert np.isclose(row.alpha_N, ols.alpha_N.mean()) and np.isclose(row.alpha_I_tobit, tobit.alpha_I.mean())


def test_sign_flip_p():
    assert sign_flip_p(np.array([1.0] * 10)) == 2 / 1024
    assert sign_flip_p(np.zeros(5)) == 1.0


def test_mock_experiment_has_zero_treatment_differences(small_config):
    run_experiment(small_config, live=False, log=lambda *a: None)
    out = analyze(small_config, live=False)
    comparisons = pd.read_csv(out / "comparisons.csv")
    costs = comparisons[comparisons.outcome.isin(["total_cost", "bullwhip"])]
    assert (costs.n_blocks == 2).all()
    # 6 weeks is too short for the 6-parameter regression: the weights are left blank, never invented.
    weights = comparisons.outcome.str.startswith("alpha_") | (comparisons.outcome == "underweighting_share")
    assert weights.sum() == 5 and (comparisons[weights].n_blocks == 0).all()  # 5 weight outcomes, 1 pair
    assert np.allclose(comparisons.mean_difference.dropna(), 0)
    assert "SYNTHETIC" in (out / "SUMMARY.md").read_text()


def test_bullwhip_links_follow_croson_and_donohue():
    """Ratio of average variances per link, and the sign test over all links of a condition."""
    from beergame.analysis import bullwhip_links
    orders = {"retailer": [4, 6], "wholesaler": [3, 7], "distributor": [1, 9], "factory": [4, 6]}  # var 2, 8, 32, 2
    weekly = pd.DataFrame([dict(chain_id=c, role=r, week=w, order=o * scale)
                           for c, scale in (("x", 1), ("y", 2)) for r, os in orders.items() for w, o in enumerate(os)])
    table = pd.DataFrame([dict(chain_id=c, condition="A", status="complete") for c in ("x", "y")])
    links = bullwhip_links(table, weekly).set_index("link")
    assert np.allclose(links.ratio_of_average_variances[:3], [4, 4, 1 / 16])
    assert list(links.increases) == [2, 2, 0, 4] and list(links.n) == [2, 2, 2, 6]
    assert np.isclose(links.sign_test_p["all links"], 0.6875)  # exact two-sided binomial, 4 of 6


def test_dummy_coded_model_gives_simple_effects_and_the_interaction():
    import pandas as pd
    from beergame.factorial import dummy_coded_model
    factors = {"AC": {"T": 0, "E": 0}, "AE": {"T": 0, "E": 1}, "TC": {"T": 1, "E": 0}, "TE": {"T": 1, "E": 1}}
    mean = {"AC": 1.0, "AE": 0.5, "TC": 3.0, "TE": 1.0}
    rows = [dict(chain_id=f"{b}_{c}", block_id=b, condition=c, y=mean[c] + shift + noise)
            for b, shift in (("b1", 0.0), ("b2", 10.0), ("b3", -4.0)) for c in mean for noise in (-0.1, 0.1)]
    model = dummy_coded_model(pd.DataFrame(rows), "y", factors, cluster="chain_id")
    assert abs(model["b"]["estimate"] - 2.0) < 1e-9      # TC - AC
    assert abs(model["c"]["estimate"] + 0.5) < 1e-9      # AE - AC
    assert abs(model["d"]["estimate"] + 1.5) < 1e-9      # (TE - AE) - (TC - AC)
    assert model["d"]["df"] == 11 and 0 <= model["d"]["p"] <= 1
