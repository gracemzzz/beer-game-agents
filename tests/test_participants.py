"""Participant mode (one conversation per participant) and the 2 x 2 hypothesis tests."""
import json

import numpy as np
import pandas as pd
import pytest

from beergame import factorial, participants
from beergame.agents import MockAgent, Reply, empty_usage
from beergame.analysis import analyze
from beergame.config import load_config
from beergame.runner import read_jsonl, run_experiment, runs_dir

INTRO = {"title": "How the Beer Game works", "file": "prompts/video_intro.md"}
EDUCATION = {"title": "Why the Beer Game goes wrong", "file": "prompts/video_education.md"}
CONTROL = {"title": "How beer labels shape taste", "file": "prompts/video_control.md"}


def make_config(tmp_path, **changes):
    config = {
        "title": "test 2x2", "mode": "participant_agents", "weeks": 8,
        "demand": {"type": "uniform", "low": 0, "high": 8},
        "blocks": {"count": 2, "first_seed": 555},
        "conditions": {
            "AC": {"fictional_seconds": 120, "factors": {"T": 0, "E": 0}, "videos": [INTRO, CONTROL]},
            "AE": {"fictional_seconds": 120, "factors": {"T": 0, "E": 1}, "videos": [INTRO, EDUCATION]},
            "TC": {"fictional_seconds": 8, "factors": {"T": 1, "E": 0}, "videos": [INTRO, CONTROL]},
            "TE": {"fictional_seconds": 8, "factors": {"T": 1, "E": 1}, "videos": [INTRO, EDUCATION]},
        },
        "prompts": {"instructions": "prompts/participant.md",
                    "time_allowance": "prompts/participant_time_allowance.md",
                    "quiz": "prompts/quiz_participant.json"},
        "memory": "full_conversation",
        "agent": {"provider": "anthropic", "model": "test-model", "max_output_tokens": 1000,
                  "price_usd_per_million_tokens": {"input": 1.0, "cached_input": 0.1, "output": 10.0}},
        "budget_usd": 1.0,
        "analysis": {"fit_weeks": 8, "comparisons": [], "factorial": True},
    }
    config.update(changes)
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "config.json").write_text(json.dumps(config))
    return load_config(tmp_path)


@pytest.fixture
def config(tmp_path):
    return make_config(tmp_path)


def quiet(*args):
    pass


def turns(config, chain_id):
    return read_jsonl(runs_dir(config, False) / chain_id / "turns.jsonl")


def test_personas_are_fixed_by_block_seed():
    assert participants.personas(555) == participants.personas(555)
    assert participants.personas(555) != participants.personas(556)
    assert len(set(participants.personas(555).values())) == 4


def test_each_participant_sees_only_their_videos_and_role(config):
    persona = participants.personas(555)["retailer"]
    education = participants.system_prompt(config, config["conditions"]["TE"], "retailer", persona)
    control = participants.system_prompt(config, config["conditions"]["TC"], "retailer", persona)
    adequate = participants.system_prompt(config, config["conditions"]["AE"], "retailer", persona)
    intro = open("prompts/video_intro.md", encoding="utf-8").read().strip()
    lesson = open("prompts/video_education.md", encoding="utf-8").read().strip()
    labels = open("prompts/video_control.md", encoding="utf-8").read().strip()
    assert intro in education and intro in control
    assert lesson in education and labels not in education
    assert labels in control and lesson not in control
    assert "8 seconds" in education and "120 seconds" in adequate
    assert persona in education and "You are the retailer" in education
    assert "cannot see the other roles' inventory" in education
    brewery = participants.system_prompt(config, config["conditions"]["AC"], "factory", persona)
    assert "You are the brewery" in brewery and "cases to brew" in brewery


def test_screen_shows_only_the_intro_fields():
    state = dict(week=3, role="wholesaler", demand=5, received=4, shipped=5, inventory=7, backlog=0,
                 net_inventory=7, supply_line=12, cost=3.5, shared_inventory={"retailer": 9})
    screen = json.loads(participants.week_message(state, 10.5))
    assert set(screen) == {"week", "role", "customer_orders", "incoming_delivery", "outgoing_delivery",
                           "inventory", "backorders", "cost_this_week", "total_cost_so_far", "reply_format"}
    assert screen["customer_orders"] == 5 and screen["total_cost_so_far"] == 10.5


def test_parse_order():
    assert participants.parse_order('{"order": 6}') == 6
    for bad in ('{"order": -1}', '{"order": 2.5}', '{"orders": 3}', '{"order": 3, "x": 1}', "six"):
        with pytest.raises(ValueError):
            participants.parse_order(bad)


def test_mock_run_saves_every_participant_turn(config):
    results = run_experiment(config, live=False, log=quiet)
    assert [s for _, s in results] == ["complete"] * 8
    saved = turns(config, "b01_TE")
    assert sum(t["kind"] == "week" for t in saved) == 4 * 8
    assert sum(t["kind"] == "quiz" for t in saved) == 4
    assert all("shared_inventory" not in t["state"] for t in saved if t["kind"] == "week")
    assert {t["role"] for t in saved} == {"retailer", "wholesaler", "distributor", "factory"}
    info = json.loads((runs_dir(config, False) / "b01_TE" / "chain.json").read_text())
    assert info["mode"] == "participant_agents" and info["synthetic"] is True
    assert info["personas"] == participants.personas(555)
    assert sorted(p.name for p in (runs_dir(config, False) / "b01_TE" / "system_prompts").iterdir()) == \
        ["distributor.md", "factory.md", "retailer.md", "wholesaler.md"]


def test_each_participant_has_its_own_memory(config):
    seen = []

    class Recorder(MockAgent):
        def reply(self, system, messages, schema, name):
            seen.append((system, len(messages)))
            return super().reply(system, messages, schema, name)

    run_experiment(config, live=False, chain_ids=["b01_AC"], agent=Recorder(), log=quiet)
    retailer = [n for system, n in seen if "You are the retailer" in system]
    assert retailer == [1, 3, 5, 7, 9, 11, 13, 15, 17]  # 8 weeks then the quiz: only its own earlier turns


class FlakyAgent(MockAgent):
    def __init__(self, fail_on):
        self.calls, self.fail_on = 0, set(fail_on)

    def reply(self, *args):
        self.calls += 1
        if self.calls in self.fail_on:
            raise ConnectionError("simulated network failure")
        return super().reply(*args)


def test_api_error_mid_week_stops_and_rerun_resumes_identically(tmp_path):
    reference = make_config(tmp_path / "a")
    run_experiment(reference, live=False, chain_ids=["b01_TC"], log=quiet)
    flaky = make_config(tmp_path / "b")
    first = run_experiment(flaky, live=False, chain_ids=["b01_TC"], agent=FlakyAgent([10]), log=quiet)
    assert first == [("b01_TC", "stopped")]
    assert run_experiment(flaky, live=False, chain_ids=["b01_TC"], log=quiet) == [("b01_TC", "complete")]

    def orders(cfg):
        return sorted((t["week"], t["role"], t["order"]) for t in turns(cfg, "b01_TC") if t["kind"] == "week")
    assert orders(flaky) == orders(reference)


def test_invalid_reply_fails_chain_and_is_kept(config):
    class Bad(MockAgent):
        def reply(self, system, messages, schema, name):
            if "You are the distributor" in system:
                return Reply(text='{"order": "lots"}', usage=empty_usage(), model="m", stop_reason="end_turn")
            return super().reply(system, messages, schema, name)

    assert run_experiment(config, live=False, chain_ids=["b01_AE"], agent=Bad(), log=quiet) == \
        [("b01_AE", "failed")]
    bad = [t for t in turns(config, "b01_AE") if not t["valid"]]
    assert len(bad) == 1 and bad[0]["role"] == "distributor" and bad[0]["order"] is None


def test_config_rejects_missing_video_and_incomplete_factorial(tmp_path):
    with pytest.raises(ValueError, match="video transcript not found"):
        make_config(tmp_path, conditions={
            "AC": {"factors": {"T": 0, "E": 0}, "videos": [{"title": "x", "file": "prompts/nope.md"}]}},
            analysis={"factorial": False})
    with pytest.raises(ValueError, match="four conditions"):
        make_config(tmp_path, conditions={"AC": {"factors": {"T": 0, "E": 0}, "videos": [INTRO]}})


def test_mock_2x2_effects_are_exactly_zero(config):
    run_experiment(config, live=False, log=quiet)
    out = analyze(config, live=False)
    tests = pd.read_csv(out / "hypothesis_tests.csv")
    assert set(tests.hypothesis) >= {"H1 (supply line)", "H1 (inventory)", "H2", "H3a", "H3b", "H4 (supply line)",
                                     "H4 (inventory)", "H5", "H6a", "H6b", "H7 (supply line)", "H7 (inventory)",
                                     "H7 (cost)"}
    assert tests.estimate.notna().all() and (tests.estimate == 0).all()
    simple = pd.read_csv(out / "simple_effects.csv")
    assert len(simple) == 20 and (simple.estimate == 0).all()  # 2 factors x 2 levels x 5 outcomes
    people = pd.read_csv(out / "participants.csv")
    assert len(people) == 32 and people.quiz_score.notna().all()


def test_factorial_recovers_known_effects():
    """Cell means built from 0/1 coding: 10 + 3T + 2E + 1TE + block effect.
    Effect-coded estimates: bT = 3 + 1/2 = 3.5, bE = 2 + 1/2 = 2.5, bTE = 1."""
    factors = {"AC": {"T": 0, "E": 0}, "AE": {"T": 0, "E": 1}, "TC": {"T": 1, "E": 0}, "TE": {"T": 1, "E": 1}}
    config = {"conditions": {k: {"factors": v} for k, v in factors.items()}}
    rng = np.random.default_rng(1)
    chains, fits = [], []
    for b in range(6):
        for name, f in factors.items():
            chain_id = f"b{b}_{name}"
            y = 10 + 3 * f["T"] + 2 * f["E"] + f["T"] * f["E"] + b
            chains.append(dict(chain_id=chain_id, block_id=f"b{b}", condition=name, status="complete",
                               total_cost=y, order_variance=y, bullwhip=y, zero_order_share=0.0,
                               alpha_N=y, alpha_I=y, alpha_N_tobit=y, alpha_I_tobit=y))
            for role, noise in zip("abcd", rng.normal(0, 1, 4) - 0):
                for method in ("ols", "tobit"):
                    fits.append(dict(chain_id=chain_id, role=role, method=method, fit_ok=True,
                                     alpha_N=y + noise, alpha_I=y + noise - 1))
    tests, cells = factorial.run(config, pd.DataFrame(chains), pd.DataFrame(fits))
    t = tests.set_index("hypothesis")
    # Effects within each group: time = 3 with control, 3 + 1 = 4 with education; education = 2 at 120 s, 3 at 8 s.
    simple = factorial.simple_effects(config, pd.DataFrame(chains), pd.DataFrame(fits),
                                      groups={"first half": ["b0", "b1", "b2"]})
    cost = simple[simple.outcome == "total_cost"].set_index(["effect", "within"])
    assert cost.estimate.to_dict() == pytest.approx({("T", "E=0"): 3, ("T", "E=1"): 4, ("E", "T=0"): 2, ("E", "T=1"): 3})
    assert (cost.n_rows == 12).all() and (cost.df == 12 - 2 - 5).all()
    assert cost.estimate_first_half.to_dict() == pytest.approx(cost.estimate.to_dict())
    weight = simple[(simple.outcome == "alpha_N") & (simple.effect == "T") & (simple.within == "E=0")].iloc[0]
    assert weight.n_rows == 48 and weight.df == 11 and weight.estimate == pytest.approx(3, abs=1.5)
    assert t.loc["H2", "estimate"] == pytest.approx(3.5) and t.loc["H5", "estimate"] == pytest.approx(2.5)
    assert t.loc["H7 (cost)", "estimate"] == pytest.approx(1.0)
    assert t.loc["H2", "df"] == 24 - 4 - 5  # chains - (intercept, T, E, TE) - (blocks - 1)
    assert t.loc["H1 (supply line)", "df"] == 23 and t.loc["H1 (supply line)", "n_rows"] == 96  # chains - 1
    # Both weights carry the same known effects; noise is identical, so alpha_N and alpha_I estimates match.
    assert t.loc["H1 (supply line)", "estimate"] == pytest.approx(t.loc["H1 (inventory)", "estimate"])
    assert t.loc["H4 (supply line) chain means", "estimate"] == pytest.approx(2.5)
    assert set(t.family) >= {"primary", "secondary", "moderation", "inventory weight"}
    # Every participant has alpha_N = alpha_I + 1 > alpha_I: all 24 per cell underweight.
    assert (cells.underweighting_n == 24).all() and (cells.sign_test_p < 1e-6).all()
    assert t.loc["H2", "direction_as_predicted"] is True or t.loc["H2", "direction_as_predicted"] == True  # noqa: E712
    assert t.loc["H5", "direction_as_predicted"] == False  # noqa: E712 (education raised cost here)


def test_sign_test_counts_underweighting_as_croson_donohue():
    # C&D (2006) p. 330: 44 of 44 underweight, sign test p < 0.0001. Two-sided binomial, ties dropped.
    person = pd.DataFrame(dict(alpha_I=[-0.3] * 44, alpha_N=[-0.1] * 44))
    result = factorial.sign_test(person)
    assert result["underweighting_n"] == 44 and result["sign_test_p"] == pytest.approx(2 * 0.5 ** 44)
    mixed = pd.DataFrame(dict(alpha_I=[-0.3, -0.3, -0.1, -0.2, np.nan], alpha_N=[-0.1, -0.2, -0.3, -0.2, 0.0]))
    result = factorial.sign_test(mixed)  # 2 under, 1 over, 1 tie, 1 not fitted
    assert result["participants_fitted"] == 4 and result["underweighting_n"] == 2
    assert result["sign_test_p"] == pytest.approx(1.0)


def test_holm_and_cluster_robust_se():
    assert factorial.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert np.isnan(factorial.holm([np.nan, 0.02])[0]) and factorial.holm([np.nan, 0.02])[1] == 0.02
    # With one observation per cluster, CR1 equals HC1: scale n/(n-k) on the sandwich.
    rng = np.random.default_rng(0)
    x = np.column_stack([np.ones(30), rng.normal(size=30)])
    y = 1 + 2 * x[:, 1] + rng.normal(size=30)
    beta, se, df = factorial.ols(y, x, clusters=np.arange(30))
    resid = y - x @ beta
    bread = np.linalg.inv(x.T @ x)
    hc1 = bread @ (x.T * resid ** 2) @ x @ bread * 30 / 28
    assert se == pytest.approx(np.sqrt(np.diag(hc1))) and df == 29


def test_live_run_refuses_without_budget_or_key(config, monkeypatch):
    from beergame.config import check_live_ready
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY is not set"):
        check_live_ready(config)
    with pytest.raises(ValueError, match="budget_usd"):
        check_live_ready(dict(config, budget_usd=None))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-value")
    check_live_ready(config)  # prices, budget and key present: allowed
