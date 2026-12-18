"""Claude Code subagent runner: the command-line game controller, driven here by scripted players."""
import json

import pandas as pd
import pytest

from beergame import subagents
from beergame.analysis import analyze
from beergame.config import load_config

from test_participants import make_config


@pytest.fixture
def config(tmp_path):
    cfg = make_config(tmp_path, runner="claude_code_subagents",
                      subagents={"squads_per_condition": 2, "brief": "prompts/subagent_brief.md", "model": "test"},
                      blocks={"count": 3, "first_seed": 555}, weeks=8)
    cfg["experiment_arg"] = str(tmp_path)
    subagents.setup(cfg)
    return cfg


@pytest.mark.parametrize("experiment,identity,experience", [
    ("03_masters_2x2", "master's student studying", "no supply-chain work experience"),
    ("04_professionals_2x2", "supply-chain operations professional", "coordinating orders and deliveries"),
])
def test_replication_matches_baseline_with_consistent_profiles(tmp_path, experiment, identity, experience):
    from beergame.config import chain_list

    old = load_config("experiments/02_participants_2x2")
    cfg = load_config(f"experiments/{experiment}")
    assert chain_list(cfg) == chain_list(old)
    for key in ("weeks", "demand", "conditions", "analysis", "memory", "runner"):
        assert cfg[key] == old[key]
    assert subagents.plan(cfg) == subagents.plan(old)
    cfg.update(experiment_dir=str(tmp_path), experiment_arg=f"experiments/{experiment}")
    subagents.setup(cfg)
    brief = subagents.cmd_brief(cfg, "AC-A-retailer")
    chain = json.loads((tmp_path / "runs/b01_AC/chain.json").read_text(encoding="utf-8"))
    for text in (brief, *chain["personas"].values()):
        assert identity in text and experience in text and "undergraduate" not in text
        assert "never played the Beer Game" in text
    screen = subagents.cmd_play(cfg, "AC-A-retailer", wait_seconds=0)
    assert "each participant's order" in screen
    if cfg["subagents"]["cohort"] == "professional":
        assert "no supply-chain work experience" not in brief and "student" not in brief


@pytest.mark.parametrize("experiment,baseline,identity", [
    ("05_business_undergrads_2x2", "02_participants_2x2", "undergraduate majoring in business administration"),
    ("06_business_masters_2x2", "03_masters_2x2", "master's student studying business administration"),
])
def test_business_cohorts_change_only_the_major(tmp_path, experiment, baseline, identity):
    import re
    from beergame.config import chain_list
    old = load_config(f"experiments/{baseline}")
    cfg = load_config(f"experiments/{experiment}")
    assert chain_list(cfg) == chain_list(old) and subagents.plan(cfg) == subagents.plan(old)
    assert {k: v for k, v in cfg["subagents"].items() if k != "major"} == old["subagents"]
    for key in ("weeks", "demand", "conditions", "analysis", "memory", "runner", "prompts", "agent"):
        assert cfg[key] == old[key]
    for agent_id, agent in subagents.plan(cfg).items():
        mine, theirs = subagents.brief_text(cfg, agent), subagents.brief_text(old, agent)
        assert mine.count(identity) == len(agent["participants"])
        # Removing the major leaves the baseline's briefing word for word.
        strip = r"(majoring in|studying) [A-Za-z ]+?\. "
        assert re.sub(strip, "", mine) == re.sub(strip, "", theirs)
    cfg.update(experiment_dir=str(tmp_path), experiment_arg=f"experiments/{experiment}")
    subagents.setup(cfg)
    chain = json.loads((tmp_path / "runs/b05_TE/chain.json").read_text(encoding="utf-8"))
    assert all(identity in text for text in chain["personas"].values())


def screens(output):
    """Parse 'P1 | week 3 | customer_orders 5 | ...' lines into {label: fields}."""
    rows = {}
    for line in output.splitlines():
        if line.startswith("P") and " | week " in line:
            parts = [p.strip() for p in line.split("|")]
            rows[parts[0]] = {k: float(v) for k, v in (p.rsplit(" ", 1) for p in parts[1:])}
    return rows


def rule(fields):
    return max(0, round(fields["customer_orders"] + 0.3 * (12 - fields["inventory"] + fields["backorders"])))


def play_all(config):
    """Round-robin over all agents, like agents running in parallel, until every quiz is answered."""
    agents = subagents.plan(config)
    for _ in range(200):
        busy = False
        for agent_id in agents:
            out = subagents.cmd_play(config, agent_id, wait_seconds=0)
            due = screens(out)
            if due:
                busy = True
                orders = " ".join(f"{label}={rule(f)}" for label, f in due.items())
                assert subagents.cmd_play(config, agent_id, orders, wait_seconds=0).startswith("Recorded")
            elif "GAME OVER" in out:
                quiz = subagents.cmd_quiz(config, agent_id)
                if "ALL DONE" not in quiz:
                    busy = True
                    labels = [p["label"] for p in agents[agent_id]["participants"]]
                    seconds = config["conditions"][agents[agent_id]["condition"]]["fictional_seconds"]
                    answers = " ".join(f"{label}=B,B,D,{seconds}" for label in labels)
                    assert "Recorded" in subagents.cmd_quiz(config, agent_id, answers)
        if not busy:
            return
    raise AssertionError("simulation did not finish")


def test_plan_keeps_roles_and_conditions_apart(config):
    agents = subagents.plan(config)
    assert len(agents) == 4 * 2 * 4  # conditions x squads x roles
    for agent in agents.values():
        assert {p["chain_id"].split("_")[1] for p in agent["participants"]} == {agent["condition"]}
    # every (chain, role) is played by exactly one agent, and no agent plays two roles of one team
    seen = [(p["chain_id"], a["role"]) for a in agents.values() for p in a["participants"]]
    assert len(seen) == len(set(seen)) == 3 * 4 * 4
    brief = subagents.cmd_brief(config, "TE-A-retailer")
    assert "Why the Beer Game goes wrong" in brief and "How beer labels shape taste" not in brief
    assert "8 seconds" in brief and "120 seconds" not in brief and "They are the retailer" in brief
    assert "cannot see the other roles' inventory" in brief


def test_full_simulation_records_every_order_and_analyzes(config):
    play_all(config)
    assert all(r["status"] == "complete" for r in subagents.status(config))
    turns = [json.loads(l) for l in open(subagents.runs(config) / "b01_TC" / "turns.jsonl")]
    assert sum(t["kind"] == "week" for t in turns) == 4 * 8 and sum(t["kind"] == "quiz" for t in turns) == 4
    assert all("shared_inventory" not in t["state"] for t in turns if t["kind"] == "week")
    out = analyze(config, live=True)
    tests = pd.read_csv(out / "hypothesis_tests.csv")
    assert (tests.estimate == 0).all()  # same rule in every condition -> no effects
    people = pd.read_csv(out / "participants.csv")
    assert len(people) == 48 and people.agent.notna().all() and people.recalled_seconds_correct.all()


def test_controller_matches_the_engine_and_participant_screens(config, tmp_path):
    """The controller's recorded states equal a direct engine run with the same orders."""
    play_all(config)
    from beergame.engine import BeerGame, demand_path
    turns = [json.loads(l) for l in open(subagents.runs(config) / "b02_AE" / "turns.jsonl")]
    weeks = {}
    for t in turns:
        if t["kind"] == "week":
            weeks.setdefault(t["week"], {})[t["role"]] = t
    game = BeerGame()
    for week, demand in enumerate(demand_path(556, 8, config["demand"]), start=1):
        for state in game.observe(demand):
            saved = weeks[week][state["role"]]["state"]
            assert saved == {k: v for k, v in state.items() if k != "shared_inventory"}
        game.commit([weeks[week][r]["order"] for r in ("retailer", "wholesaler", "distributor", "factory")])


def test_stale_status_is_derived_only_from_a_full_unique_turn_log(config):
    from beergame.analysis import load_participants, load_runs

    play_all(config)
    folder = subagents.runs(config) / "b01_TC"
    path = folder / "chain.json"
    info = json.loads(path.read_text())
    info.update(status="running", quiz_scores={})
    path.write_text(json.dumps(info))
    saved = path.read_bytes()
    assert subagents.result_info(path)["status"] == "complete"
    assert all(r["status"] == "complete" for r in subagents.status(config))
    assert len(load_participants(config, True)) == 48
    chains, _ = load_runs(config, True)
    assert (chains.status == "complete").all()
    assert path.read_bytes() == saved
    turns = folder / "turns.jsonl"
    lines = turns.read_text().splitlines()
    # Same number of rows, but a duplicated quiz cannot stand in for the missing one.
    turns.write_text("\n".join(lines[:-1] + [lines[-2]]) + "\n")
    assert subagents.result_info(path)["status"] == "running"


def test_bad_input_is_rejected_and_not_recorded(config):
    out = subagents.cmd_play(config, "AC-A-wholesaler", wait_seconds=0)
    labels = list(screens(out))
    assert labels == ["P1", "P2"]
    for bad in ("P1=4", "P1=4 P2=x", "P1=-1 P2=3", "P1=2.5 P2=3", "P1=1 P1=2 P2=3", "P1=4 P2=4 P3=4"):
        assert subagents.cmd_play(config, "AC-A-wholesaler", bad, wait_seconds=0).startswith("NOT RECORDED")
    assert not (subagents.runs(config) / "b01_AC" / "pending.json").exists()
    out = subagents.cmd_play(config, "AC-A-wholesaler", "P1=4 P2=5", wait_seconds=0)
    assert out.startswith("Recorded week 1") and "WAITING" in out
    # a second submission for the same week is not accepted
    assert "nothing was recorded" in subagents.cmd_play(config, "AC-A-wholesaler", "P1=9 P2=9", wait_seconds=0)
    pending = json.loads((subagents.runs(config) / "b01_AC" / "pending.json").read_text())
    assert pending == {"1": {"wholesaler": pending["1"]["wholesaler"]}} and pending["1"]["wholesaler"]["order"] == 4


def test_setup_refuses_a_changed_plan(config):
    config["subagents"]["squads_per_condition"] = 3
    with pytest.raises(RuntimeError, match="different plan"):
        subagents.setup(config)


def test_live_api_run_is_refused_for_subagent_experiments(config, monkeypatch):
    from beergame.config import check_live_ready
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    with pytest.raises(ValueError, match="Claude Code subagents"):
        check_live_ready(config)


def test_audit_flags_any_tool_call_other_than_own_commands(config, tmp_path):
    exp = config["experiment_arg"]

    def transcript(name, agent_id, calls):
        rows = [{"type": "user", "message": {"role": "user", "content": f"... Your agent id is {agent_id}. ... {exp} ..."}}]
        for i, (tool, command) in enumerate(calls):
            rows.append({"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "tool_use", "id": f"{name}{i}", "name": tool, "input": {"command": command}}]}})
        (tmp_path / "t").mkdir(exist_ok=True)
        (tmp_path / "t" / f"agent-{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows))

    transcript("good", "TE-A-retailer", [("Bash", f"cd /repo && python simulate.py {exp} brief TE-A-retailer"),
                                          ("Bash", f'python simulate.py {exp} play TE-A-retailer --orders "P1=4 P2=3"'),
                                          ("SubagentHandback", "")])
    transcript("bad", "TC-B-brewery", [("Bash", f"python simulate.py {exp} brief TC-B-brewery"),
                                        ("Read", ""), ("Bash", "cat HANDOFF.md"),
                                        ("Bash", f"python simulate.py {exp} play TC-B-retailer")])
    result = subagents.audit(config, tmp_path / "t")
    assert result["agents"]["TE-A-retailer"]["violations"] == []
    assert len(result["agents"]["TC-B-brewery"]["violations"]) == 3  # Read, cat, another agent's id
    assert result["total_violations"] == 3 and "AC-A-retailer" in result["agents_without_transcript"]


def test_figures_are_drawn_from_results(config):
    pytest.importorskip("matplotlib")
    from beergame import figures
    play_all(config)
    out = analyze(config, live=True)
    paths = figures.draw(out, synthetic=True)
    assert [p.name.split("_")[0] for p in paths] == [str(i) for i in range(1, 21)]
    assert all(p.stat().st_size > 10_000 for p in paths)


def test_persona_bar_charts_match_cell_means(config, tmp_path):
    pytest.importorskip("matplotlib")
    from beergame import persona_figures
    play_all(config)
    out = analyze(config, live=True)
    paths = persona_figures.draw({"First": out.parent, "Second": out.parent}, tmp_path / "bars")
    assert [p.name for p in paths][:2] == ["0_all_metrics.png", "1_alpha_N.png"] and len(paths) == 8
    table = pd.read_csv(paths[-1])
    cells = pd.read_csv(out / "cell_means.csv").set_index("condition")
    for metric in ("alpha_N", "total_cost", "bullwhip"):
        mine = table[(table.cohort == "Second") & (table.metric == metric)].set_index("condition")["mean"]
        assert (mine - cells[metric]).abs().max() < 1e-9
    under = table[(table.cohort == "First") & (table.metric == "underweighting")].set_index("condition")["mean"]
    assert (under - 100 * cells.underweighting_share).abs().max() < 1e-9


def test_persona_bar_charts_take_five_cohorts_with_styles(config, tmp_path):
    pytest.importorskip("matplotlib")
    from beergame import persona_figures
    play_all(config)
    out = analyze(config, live=True).parent
    names = ["U", "BU", "M", "BM", "P"]
    styles = {"BU": ("#184f95", "//"), "BM": ("#a8481a", "//")}
    paths = persona_figures.draw({n: out for n in names}, tmp_path / "bars", styles)
    assert all(p.stat().st_size > 10_000 for p in paths[:-1])
    assert list(pd.read_csv(paths[-1]).cohort.unique()) == names


def test_figure_p_values_are_reported_as_thresholds():
    pytest.importorskip("matplotlib")
    from beergame.figures import fmt_p
    assert [fmt_p(p) for p in (0.0001, 0.005, 0.03, 0.102)] == ["< .001", "< .01", "< .05", "= .10"]
    assert fmt_p(float("nan")) == "n/a"
