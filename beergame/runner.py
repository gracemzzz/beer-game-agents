"""Play Beer Game chains with a model. One conversation plays all four roles of one chain.

Each chain gets a folder  <experiment>/runs/<chain_id>/  (runs_mock/ for the mock agent):

    chain.json          settings, status, progress (rewritten after every turn)
    system_prompt.md    exact system prompt sent with every request
    turns.jsonl         one line per turn: state shown, message sent, reply, parsed orders, tokens, cost
    raw_responses.jsonl full provider responses, for audit

Rules (inherited from the old project, see HANDOFF.md):
  - The model chooses every order. No defaults, no random fill-ins, no silent re-asking.
  - An invalid reply stops the chain with status "failed"; it is kept as-is.
  - An API error or the budget cap stops the chain with status "stopped"; rerunning resumes it.
  - Resuming replays saved orders through a fresh engine and checks every state matches.
"""
from __future__ import annotations

import json
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import prompts
from .agents import make_agent
from .budget import Budget, BudgetExceeded
from .config import chain_list
from .engine import ROLES, BeerGame, demand_path, student_profiles


class ApiCallFailed(RuntimeError):
    pass


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def runs_dir(config: dict, live: bool) -> Path:
    return Path(config["experiment_dir"]) / ("runs" if live else "runs_mock")


def write_json(path: Path, value) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # On Windows a short-lived reader can prevent atomic replacement. Retry
    # only the rename of the already-written bytes, never the player's turn.
    for attempt in range(6):
        try:
            os.replace(temporary, path)
            return
        except PermissionError as error:
            if getattr(error, "winerror", None) not in (5, 32, 33) or attempt == 5:
                raise
            time.sleep(0.05 * 2 ** attempt)


def append_jsonl(path: Path, value) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(value, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ------------------------------------------------------------------ experiment ----

def run_experiment(config: dict, live: bool, chain_ids=None, workers: int = 1,
                   restart_failed: bool = False, agent=None, log=print) -> list:
    """Run (or resume) every chain. Returns [(chain_id, status), ...]."""
    folder = runs_dir(config, live)
    folder.mkdir(parents=True, exist_ok=True)
    agent = agent or make_agent(config["agent"], live)
    prices = config["agent"]["price_usd_per_million_tokens"] if live else \
        dict(input=0, cached_input=0, output=0)
    budget = Budget(folder / "spend_ledger.jsonl", config.get("budget_usd") or 0, prices)
    chains = chain_list(config)
    if chain_ids:
        unknown = set(chain_ids) - {c["chain_id"] for c in chains}
        if unknown:
            raise ValueError(f"unknown chain ids: {sorted(unknown)}")
        chains = [c for c in chains if c["chain_id"] in chain_ids]
    if restart_failed:
        for chain in chains:
            info_path = folder / chain["chain_id"] / "chain.json"
            if info_path.exists() and json.loads(info_path.read_text())["status"] == "failed":
                target = folder / "_failed_attempts" / f"{chain['chain_id']}__{int(time.time())}"
                target.parent.mkdir(exist_ok=True)
                shutil.move(str(info_path.parent), str(target))
                log(f"{chain['chain_id']}: failed attempt moved to {target.relative_to(folder)}")

    if config.get("mode") == "participant_agents":
        from .participants import run_chain as play
    else:
        play = run_chain

    def one(chain):
        status = play(config, chain, agent, budget, folder / chain["chain_id"], live, log)
        return chain["chain_id"], status

    if workers <= 1:
        results = [one(chain) for chain in chains]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(one, chains))
    log(f"Spent so far in {folder.name}/: ${budget.spent:.4f} of ${budget.cap:.2f} budget")
    return results


def experiment_status(config: dict, live: bool) -> list:
    rows = []
    for chain in chain_list(config):
        info_path = runs_dir(config, live) / chain["chain_id"] / "chain.json"
        info = json.loads(info_path.read_text()) if info_path.exists() else {}
        rows.append(dict(chain_id=chain["chain_id"], status=info.get("status", "not started"),
                         completed_weeks=info.get("completed_weeks", 0), weeks=config["weeks"],
                         cost_usd=info.get("cost_usd", 0.0), note=info.get("stop_reason", "")))
    return rows


# ------------------------------------------------------------------ one chain ----

def run_chain(config: dict, chain: dict, agent, budget: Budget, folder: Path, live: bool, log=print) -> str:
    condition = config["conditions"][chain["condition"]]
    system = prompts.system_prompt(config, condition)
    agent_settings = dict(provider=agent.provider, model=agent.model,
                          max_output_tokens=config["agent"]["max_output_tokens"] if live else None,
                          options=config["agent"].get("options") if live else None,
                          prices=config["agent"].get("price_usd_per_million_tokens") if live else None)
    folder.mkdir(parents=True, exist_ok=True)
    info_path, turns_path = folder / "chain.json", folder / "turns.jsonl"

    if info_path.exists():
        info = json.loads(info_path.read_text(encoding="utf-8"))
        if info["status"] in ("complete", "failed"):
            return info["status"]
        if (info["system_prompt_sha256"] != prompts.sha256(system) or info["agent"] != agent_settings
                or info["memory"] != config["memory"]):
            raise RuntimeError(f"{chain['chain_id']}: prompt, agent or memory settings changed since this "
                               "chain started. Do not mix settings within a chain; use a new experiment folder.")
    else:
        info = dict(chain, condition_settings=condition, weeks=config["weeks"], demand=config["demand"],
                    memory=config["memory"], agent=agent_settings, synthetic=not live,
                    system_prompt_sha256=prompts.sha256(system), status="running",
                    completed_weeks=0, cost_usd=0.0, created_utc=now())
        (folder / "system_prompt.md").write_text(system, encoding="utf-8")
        write_json(info_path, info)

    demand = demand_path(chain["seed"], config["weeks"], config["demand"])
    students = student_profiles(chain["seed"])
    quiz = prompts.load_quiz(config)
    ask_seconds = condition.get("fictional_seconds") is not None
    game, history, conversation = BeerGame(), [], []

    # Resume: replay saved turns and check that every state matches.
    turns = read_jsonl(turns_path)
    for turn in turns:
        if turn["kind"] == "week":
            states = game.observe(demand[turn["week"] - 1])
            if states != turn["states"]:
                raise RuntimeError(f"{chain['chain_id']}: replay of week {turn['week']} does not match saved state")
            game.commit(turn["orders"])
            history.append(dict(week=turn["week"], customer_demand=turn["customer_demand"],
                                orders=dict(zip(ROLES, turn["orders"]))))
        conversation += [dict(role="user", content=turn["user_message"]),
                         dict(role="assistant", content=turn["reply_text"])]
    quiz_done = any(t["kind"] == "quiz" for t in turns)

    def save(**changes):
        info.update(changes, updated_utc=now())
        write_json(info_path, info)

    def ask(kind, user_message, schema, name):
        """One model call. Returns (reply, turn_record_base) or raises."""
        convo = (conversation if config["memory"] == "full_conversation" else []) + \
            [dict(role="user", content=user_message)]
        reserve = budget.worst_case(len(system) + sum(len(m["content"]) for m in convo),
                                    config["agent"]["max_output_tokens"])
        budget.reserve(reserve)
        started, clock = now(), time.monotonic()
        entry = dict(chain_id=chain["chain_id"], turn=len(turns) + 1, kind=kind)
        try:
            reply = agent.reply(system, convo, schema, name)
        except Exception as error:
            budget.settle(reserve, dict(entry, status="api_error", error=repr(error)))
            raise ApiCallFailed(f"{type(error).__name__}: {error}") from error
        cost = budget.settle(reserve, dict(entry, status="ok", model=reply.model, usage=reply.usage))
        append_jsonl(folder / "raw_responses.jsonl", dict(turn=len(turns) + 1, response=reply.raw))
        record = dict(turn=len(turns) + 1, kind=kind, user_message=user_message, reply_text=reply.text,
                      usage=reply.usage, cost_usd=cost, model_reported=reply.model,
                      stop_reason=reply.stop_reason, started_utc=started,
                      elapsed_s=round(time.monotonic() - clock, 3))
        return record

    def finish_turn(record):
        append_jsonl(turns_path, record)
        turns.append(record)
        conversation.extend([dict(role="user", content=record["user_message"]),
                             dict(role="assistant", content=record["reply_text"])])
        save(cost_usd=round(info["cost_usd"] + record["cost_usd"], 6))

    try:
        while game.week < config["weeks"]:
            week = game.week + 1
            states = game.observe(demand[week - 1])
            message = prompts.week_message(states, students, history)
            record = ask("week", message, prompts.ORDER_SCHEMA, "beer_game_orders")
            record.update(week=week, customer_demand=demand[week - 1], states=states)
            try:
                record.update(orders=prompts.parse_orders(record["reply_text"]), valid=True, error=None)
            except ValueError as error:
                record.update(orders=None, valid=False, error=str(error))
                finish_turn(record)
                save(status="failed", stop_reason=f"week {week}: invalid reply: {error}")
                log(f"{chain['chain_id']}: FAILED at week {week} (invalid reply: {error})")
                return "failed"
            finish_turn(record)
            game.commit(record["orders"])
            history.append(dict(week=week, customer_demand=demand[week - 1],
                                orders=dict(zip(ROLES, record["orders"]))))
            save(completed_weeks=week)
            log(f"{chain['chain_id']}: week {week}/{config['weeks']} orders {record['orders']}")

        if quiz and not quiz_done:
            record = ask("quiz", prompts.quiz_message(quiz, ask_seconds),
                         prompts.quiz_schema(quiz, ask_seconds), "beer_game_quiz")
            try:
                answers = prompts.parse_quiz(record["reply_text"], quiz, ask_seconds)
                record.update(answers=answers, quiz_score=prompts.score_quiz(answers, quiz),
                              valid=True, error=None)
            except ValueError as error:
                record.update(answers=None, quiz_score=None, valid=False, error=str(error))
            finish_turn(record)
            save(quiz_score=record["quiz_score"], quiz_questions=len(quiz),
                 recalled_seconds=(record["answers"] or {}).get("fictional_student_seconds"))
    except (BudgetExceeded, ApiCallFailed) as error:
        save(status="stopped", stop_reason=str(error))
        log(f"{chain['chain_id']}: STOPPED ({error}). Rerun the same command to resume.")
        return "stopped"

    save(status="complete", stop_reason="", completed_utc=now())
    log(f"{chain['chain_id']}: complete")
    return "complete"
