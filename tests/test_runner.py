import json

import pytest

from beergame import prompts, runner
from beergame.agents import MockAgent, Reply, empty_usage
from beergame.runner import read_jsonl, run_experiment, runs_dir


@pytest.mark.parametrize("failures", [1, 6])
def test_windows_replace_retries_same_payload_and_preserves_old_file_on_failure(tmp_path, monkeypatch, failures):
    path = tmp_path / "state.json"
    runner.write_json(path, {"week": 1})
    replace = runner.os.replace
    attempts = []

    def temporarily_busy(source, target):
        attempts.append(json.loads(source.read_text(encoding="utf-8")))
        if len(attempts) <= failures:
            error = PermissionError("file in use")
            error.winerror = 5
            raise error
        replace(source, target)

    monkeypatch.setattr(runner.os, "replace", temporarily_busy)
    monkeypatch.setattr(runner.time, "sleep", lambda _: None)
    if failures == 6:
        with pytest.raises(PermissionError):
            runner.write_json(path, {"week": 2})
        assert json.loads(path.read_text()) == {"week": 1}
        assert len(attempts) == 6
    else:
        runner.write_json(path, {"week": 2})
        assert json.loads(path.read_text()) == {"week": 2}
        assert len(attempts) == 2
    assert all(value == {"week": 2} for value in attempts)


class FlakyAgent(MockAgent):
    """Mock agent whose API 'fails' on chosen call numbers."""
    def __init__(self, fail_on):
        self.calls, self.fail_on = 0, set(fail_on)

    def reply(self, *args):
        self.calls += 1
        if self.calls in self.fail_on:
            raise ConnectionError("simulated network failure")
        return super().reply(*args)


class TextAgent(MockAgent):
    """Returns fixed text and usage, like a real API reply."""
    provider, model = "openai", "test-model"

    def __init__(self, text, usage=None):
        self.text, self.usage = text, usage or empty_usage()

    def reply(self, system, messages, schema, name):
        return Reply(text=self.text, usage=dict(self.usage), model=self.model, stop_reason="completed")


def turns(config, chain_id, live=False):
    return read_jsonl(runs_dir(config, live) / chain_id / "turns.jsonl")


def test_mock_run_completes_and_saves_every_turn(small_config):
    results = run_experiment(small_config, live=False, log=lambda *a: None)
    assert [s for _, s in results] == ["complete"] * 4
    saved = turns(small_config, "b01_A")
    assert [t["kind"] for t in saved] == ["week"] * 6 + ["quiz"]
    assert all(t["valid"] for t in saved)
    info = json.loads((runs_dir(small_config, False) / "b01_A" / "chain.json").read_text())
    assert info["synthetic"] is True and info["completed_weeks"] == 6


def test_blocks_are_matched_across_conditions(small_config):
    run_experiment(small_config, live=False, log=lambda *a: None)
    a = [t["customer_demand"] for t in turns(small_config, "b01_A") if t["kind"] == "week"]
    b = [t["customer_demand"] for t in turns(small_config, "b01_B") if t["kind"] == "week"]
    other = [t["customer_demand"] for t in turns(small_config, "b02_A") if t["kind"] == "week"]
    assert a == b and a != other


def test_full_conversation_memory_grows(small_config):
    seen = []

    class Recorder(MockAgent):
        def reply(self, system, messages, schema, name):
            seen.append(len(messages))
            return super().reply(system, messages, schema, name)

    run_experiment(small_config, live=False, chain_ids=["b01_A"], agent=Recorder(), log=lambda *a: None)
    assert seen == [1, 3, 5, 7, 9, 11, 13]


def test_api_error_stops_and_rerun_resumes_identically(small_config, tmp_path):
    # Uninterrupted reference run.
    run_experiment(small_config, live=False, chain_ids=["b01_A"], log=lambda *a: None)
    reference = [t["orders"] for t in turns(small_config, "b01_A") if t["kind"] == "week"]
    # Same chain with a failure at call 3, in a second experiment folder.
    other = dict(small_config, experiment_dir=str(tmp_path / "second"))
    status = run_experiment(other, live=False, chain_ids=["b01_A"], agent=FlakyAgent([3]), log=lambda *a: None)
    assert status == [("b01_A", "stopped")]
    assert len(turns(other, "b01_A")) == 2
    status = run_experiment(other, live=False, chain_ids=["b01_A"], log=lambda *a: None)
    assert status == [("b01_A", "complete")]
    assert [t["orders"] for t in turns(other, "b01_A") if t["kind"] == "week"] == reference


def test_invalid_reply_fails_chain_without_filling_orders(small_config):
    status = run_experiment(small_config, live=False, chain_ids=["b01_A"],
                            agent=TextAgent('{"retailer": 4}'), log=lambda *a: None)
    assert status == [("b01_A", "failed")]
    saved = turns(small_config, "b01_A")
    assert len(saved) == 1 and saved[0]["valid"] is False and saved[0]["orders"] is None
    # A failed chain is not silently retried...
    assert run_experiment(small_config, live=False, chain_ids=["b01_A"], log=lambda *a: None) == [("b01_A", "failed")]
    # ...unless explicitly restarted; the failed attempt is kept.
    assert run_experiment(small_config, live=False, chain_ids=["b01_A"], restart_failed=True,
                          log=lambda *a: None) == [("b01_A", "complete")]
    assert len(list((runs_dir(small_config, False) / "_failed_attempts").iterdir())) == 1


def test_budget_cap_stops_live_run(small_config):
    usage = dict(empty_usage(), input_tokens=100_000, output_tokens=10_000)  # $0.20 per call
    agent = TextAgent('{"retailer": 4, "wholesaler": 4, "distributor": 4, "factory": 4}', usage)
    status = run_experiment(small_config, live=True, chain_ids=["b01_A"], agent=agent, log=lambda *a: None)
    assert status == [("b01_A", "stopped")]
    ledger = read_jsonl(runs_dir(small_config, True) / "spend_ledger.jsonl")
    assert sum(e["cost_usd"] for e in ledger) <= 1.0
    # Each call really costs $0.20; the 6th is refused because spent ($1.00) + its worst case > cap.
    assert len(ledger) == 5 and len(turns(small_config, "b01_A", live=True)) == 5


def test_changed_prompt_settings_refuse_to_resume(small_config):
    run_experiment(small_config, live=False, chain_ids=["b01_A"], agent=FlakyAgent([2]), log=lambda *a: None)
    small_config["conditions"]["A"]["fictional_seconds"] = 60
    with pytest.raises(RuntimeError, match="changed"):
        run_experiment(small_config, live=False, chain_ids=["b01_A"], log=lambda *a: None)


def test_week_message_hides_future_and_answers():
    from beergame.engine import BeerGame, student_profiles
    states = BeerGame().observe(5)
    message = json.loads(prompts.week_message(states, student_profiles(1), []))
    assert set(message) == {"week", "students", "roles", "shared_inventory", "recent_history", "reply_format"}
    quiz = json.loads(prompts.quiz_message(prompts.load_quiz({"prompts": {"quiz": "prompts/quiz.json"}}), True))
    assert "correct_answer" not in json.dumps(quiz)


def test_parse_orders():
    assert prompts.parse_orders('{"retailer": 1, "wholesaler": 0, "distributor": 3, "factory": 9}') == [1, 0, 3, 9]
    assert prompts.parse_orders('Sure:\n```json\n{"retailer":1,"wholesaler":2,"distributor":3,"factory":4}\n```') == [1, 2, 3, 4]
    for bad in ('{"retailer": 1}', '{"retailer": -1, "wholesaler": 0, "distributor": 0, "factory": 0}',
                '{"retailer": 1.5, "wholesaler": 0, "distributor": 0, "factory": 0}', 'no json', '[1,2,3,4]'):
        with pytest.raises(ValueError):
            prompts.parse_orders(bad)


def test_system_prompt_differs_only_where_conditions_differ(small_config):
    a = prompts.system_prompt(small_config, small_config["conditions"]["A"])
    b = prompts.system_prompt(small_config, small_config["conditions"]["B"])
    assert a.replace("120 seconds", "8 seconds") == b
    assert "{seconds}" not in a
