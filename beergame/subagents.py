"""Claude Code subagent runner: the game engine as a command-line controller that agents call.

Used when config.json has "runner": "claude_code_subagents". No API calls and no API cost:
the participants are played by fresh Claude Code agents launched from a Claude Code session.
`simulate.py` is the command line; this module holds the logic.

Assignment (plan()):
  - Each agent plays ONE role (e.g. wholesaler) in SEVERAL teams of ONE condition. It never sees
    two roles of the same team (no information sharing) and never sees another condition's
    videos or time allowance.
  - A squad = the four agents (one per role) that share a set of teams. A team can only advance
    a week when all four agents of its squad have submitted that week's orders, so the four
    agents of a squad must run at the same time.
  - Blocks are split into `subagents.squads_per_condition` squads per condition.

Data (same format as participant mode, so analyze.py works unchanged), in <experiment>/runs/:
    agents.json                  the plan: agent id -> condition, squad, role, participants
    _agents/<agent>/brief.md     exact briefing printed to that agent
    _agents/<agent>/log.jsonl    every command the agent ran, with what was printed
    <chain>/chain.json           settings, personas, which agent played each role, status
    <chain>/turns.jsonl          one line per accepted order or quiz answer
    <chain>/pending.json         orders already submitted for the chain's current week

Rules: agents choose every order. Malformed input (wrong participant list, non-integer) is
rejected with a message and not recorded, like a form that refuses invalid input; an accepted
order is final. All writes happen under one file lock, so agents can run in parallel.
"""
from __future__ import annotations

import os
import json
import time
from contextlib import contextmanager
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl

from . import prompts
from .config import chain_list
from .engine import MAX_ORDER, ROLES, BeerGame, demand_path
from .participants import (DISPLAY_NAME, ORDER_FROM, SECONDS_KEY, persona_text, persona_traits,
                           week_message)
from .runner import append_jsonl, now, read_jsonl, write_json

RUNNER = "claude_code_subagents"
SCREEN_FIELDS = ("customer_orders", "incoming_delivery", "outgoing_delivery", "inventory", "backorders",
                 "cost_this_week", "total_cost_so_far")
ROLE_TEXT_THEY = {
    "retailer": "They are the retailer. Their customers are the people who buy beer. "
                "They order beer from the wholesaler.",
    "wholesaler": "They are the wholesaler. Their customer is the retailer. They order beer from the distributor.",
    "distributor": "They are the distributor. Their customer is the wholesaler. They order beer from the brewery.",
    "factory": "They are the brewery. Their customer is the distributor. They make the beer: their order is "
               "the number of cases they decide to brew, and their incoming delivery is the beer that "
               "finished brewing this week.",
}
TIME_TEXT = ("# Time per decision\n\nEach of these students has {seconds} seconds to enter each weekly order. "
             "Portray the choice each would make with that much time. The time limit is part of the students' "
             "situation in the session; it does not limit how long you actually take. The videos and the "
             "questions after the game are untimed.")


def runs(config) -> Path:
    return Path(config["experiment_dir"]) / "runs"


@contextmanager
def locked(config):
    folder = runs(config)
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / ".lock", "a+b") as handle:
        if os.name == "nt":
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            fcntl.flock(handle, fcntl.LOCK_EX)
        yield  # Closing the handle releases the lock, including on exceptions.



# -------------------------------------------------------------------- plan ----

def plan(config) -> dict:
    """agent id -> {condition, squad, role, participants: [{label, chain_id}]}. Deterministic."""
    blocks = sorted({c["block_id"] for c in chain_list(config)})
    n = config["subagents"]["squads_per_condition"]
    size, extra = divmod(len(blocks), n)
    groups, start = [], 0
    for i in range(n):
        end = start + size + (1 if i < extra else 0)
        groups.append(blocks[start:end])
        start = end
    agents = {}
    for condition in config["conditions"]:
        for s, group in enumerate(groups):
            squad = f"{condition}-{chr(65 + s)}"
            for role in ROLES:
                agents[f"{squad}-{DISPLAY_NAME[role]}"] = dict(
                    condition=condition, squad=squad, role=role,
                    participants=[dict(label=f"P{i + 1}", chain_id=f"{block}_{condition}")
                                  for i, block in enumerate(group)])
    return agents


def cohort_traits(config, seed: int) -> dict:
    """The block's seeded traits, with every major set to subagents.major when the config fixes one."""
    traits = persona_traits(seed)
    major = config["subagents"].get("major")
    if major:
        for t in traits.values():
            t["major"] = major
    return traits


def participant_noun(config) -> str:
    return "participant" if "cohort" in config["subagents"] else "student"


def brief_text(config, agent: dict) -> str:
    cohort = config["subagents"].get("cohort", "undergraduate")
    condition = config["conditions"][agent["condition"]]
    chains = {c["chain_id"]: c for c in chain_list(config)}
    videos = "\n\n".join(f"## Video {i}: {v['title']}\n\n{prompts.read_text(v['file'])}"
                         for i, v in enumerate(condition["videos"], start=1))
    people = "\n".join(
        f"- **{p['label']}**: {persona_text(cohort_traits(config, chains[p['chain_id']]['seed'])[agent['role']], 'they', cohort)}"
        for p in agent["participants"])
    allowance = TIME_TEXT.replace("student", participant_noun(config)).replace("{seconds}", str(condition["fictional_seconds"])) \
        if condition.get("fictional_seconds") is not None else ""
    text = prompts.read_text(config["subagents"]["brief"])
    for key, value in (("{count}", str(len(agent["participants"]))), ("{videos}", videos),
                       ("{participants}", people), ("{role}", ROLE_TEXT_THEY[agent["role"]]),
                       ("{time_allowance}", allowance), ("{order_from}", ORDER_FROM[agent["role"]])):
        text = text.replace(key, value)
    return text.replace("\n\n\n\n", "\n\n").strip() + "\n"


def setup(config) -> dict:
    """Create runs/agents.json, each agent's brief and each chain's chain.json. Safe to rerun."""
    agents = plan(config)
    folder = runs(config)
    with locked(config):
        saved = folder / "agents.json"
        if saved.exists() and json.loads(saved.read_text()) != agents:
            raise RuntimeError("runs/agents.json exists with a different plan. Do not change a started run; "
                               "use a new experiment folder.")
        write_json(saved, agents)
        for agent_id, agent in agents.items():
            path = folder / "_agents" / agent_id
            path.mkdir(parents=True, exist_ok=True)
            text = brief_text(config, agent)
            if (path / "brief.md").exists() and (path / "brief.md").read_text(encoding="utf-8") != text:
                raise RuntimeError(f"{agent_id}: briefing changed since the run started. Use a new experiment folder.")
            (path / "brief.md").write_text(text, encoding="utf-8")
        by_chain = {}
        for agent_id, agent in agents.items():
            for p in agent["participants"]:
                by_chain.setdefault(p["chain_id"], {})[agent["role"]] = dict(agent=agent_id, label=p["label"])
        for chain in chain_list(config):
            info_path = folder / chain["chain_id"] / "chain.json"
            if info_path.exists():
                continue
            info_path.parent.mkdir(parents=True, exist_ok=True)
            write_json(info_path, dict(
                chain, mode="participant_agents", runner=RUNNER,
                condition_settings=config["conditions"][chain["condition"]], weeks=config["weeks"],
                demand=config["demand"], memory="agent_context", synthetic=False,
                agent=dict(provider="claude_code_subagent", model=config["subagents"]["model"]),
                personas={role: persona_text(t, cohort=config["subagents"].get("cohort", "undergraduate"))
                         for role, t in cohort_traits(config, chain["seed"]).items()},
                players={role: by_chain[chain["chain_id"]][role] for role in ROLES},
                status="running", completed_weeks=0, cost_usd=0.0, created_utc=now()))
    return agents


# ------------------------------------------------------------- chain state ----

def chain_state(config, chain_id: str) -> dict:
    """Replay a chain's accepted orders through a fresh engine."""
    folder = runs(config) / chain_id
    info = json.loads((folder / "chain.json").read_text())
    turns = read_jsonl(folder / "turns.jsonl")
    demand = demand_path(info["seed"], config["weeks"], config["demand"])
    game, totals = BeerGame(), {role: 0.0 for role in ROLES}
    weeks = {}
    for t in turns:
        if t["kind"] == "week":
            weeks.setdefault(t["week"], {})[t["role"]] = t
    states = None
    while game.week < config["weeks"]:
        week = game.week + 1
        states = {s["role"]: {k: v for k, v in s.items() if k != "shared_inventory"}
                  for s in game.observe(demand[week - 1])}
        if len(weeks.get(week, {})) < 4:
            break
        for role in ROLES:
            if weeks[week][role]["state"] != states[role]:
                raise RuntimeError(f"{chain_id}: replay of week {week} ({role}) does not match saved state")
            totals[role] += states[role]["cost"]
        game.commit([weeks[week][role]["order"] for role in ROLES])
        states = None
    pending_path = folder / "pending.json"
    pending = json.loads(pending_path.read_text()) if pending_path.exists() else {}
    quiz = {t["role"]: t for t in turns if t["kind"] == "quiz"}
    # observe() already advanced game.week to the open week; when every week is committed, states is None.
    current = game.week if states is not None else game.week + 1
    return dict(info=info, turns=turns, demand=demand, week=current, states=states, totals=totals,
                pending=pending, quiz=quiz, game_over=states is None and game.week >= config["weeks"])


def screen_line(label: str, state: dict, total: float) -> str:
    screen = json.loads(week_message(state, total))
    return f"{label} | week {screen['week']} | " + " | ".join(f"{k} {screen[k]}" for k in SCREEN_FIELDS)


def awaiting(config, agent: dict) -> list:
    """[(label, chain_id, state_dict)] for this agent's participants whose order is due now."""
    due = []
    for p in agent["participants"]:
        s = chain_state(config, p["chain_id"])
        if s["game_over"] or s["states"] is None:
            continue
        if agent["role"] not in s["pending"].get(str(s["week"]), {}):
            due.append((p["label"], p["chain_id"], s))
    return due


# ---------------------------------------------------------------- commands ----

def _log(config, agent_id, command, argument, output):
    append_jsonl(runs(config) / "_agents" / agent_id / "log.jsonl",
                 dict(utc=now(), command=command, argument=argument, output=output))


def _agent(config, agent_id):
    agents = json.loads((runs(config) / "agents.json").read_text())
    if agent_id not in agents:
        raise SystemExit(f"Unknown agent id {agent_id!r}.")
    return agents[agent_id]


def cmd_brief(config, agent_id) -> str:
    _agent(config, agent_id)
    text = (runs(config) / "_agents" / agent_id / "brief.md").read_text(encoding="utf-8")
    _log(config, agent_id, "brief", None, "(brief.md)")
    return text


def _parse_orders(text: str, labels: list) -> dict:
    orders = {}
    for item in (text or "").replace(",", " ").split():
        if "=" not in item:
            raise ValueError(f"cannot read {item!r}; write LABEL=NUMBER, e.g. P1=4")
        label, value = item.split("=", 1)
        label = label.strip().upper()
        if label in orders:
            raise ValueError(f"{label} appears twice")
        try:
            number = int(value)
        except ValueError:
            raise ValueError(f"{label}: {value!r} is not a whole number") from None
        if str(number) != value.strip().lstrip("+") or not 0 <= number <= MAX_ORDER:
            raise ValueError(f"{label}: order must be a whole number from 0 to {MAX_ORDER}")
        orders[label] = number
    if sorted(orders) != sorted(labels):
        raise ValueError(f"give exactly one order for each of {', '.join(labels)} (got {', '.join(orders) or 'none'})")
    return orders


def _submit(config, agent_id, agent, text) -> str:
    due = awaiting(config, agent)
    if not due:
        return "No orders are due from you right now; nothing was recorded."
    labels = [label for label, _, _ in due]
    try:
        orders = _parse_orders(text, labels)
    except ValueError as error:
        return f"NOT RECORDED: {error}. Submit again."
    role = agent["role"]
    for label, chain_id, s in due:
        folder = runs(config) / chain_id
        week = s["week"]
        pending = s["pending"]
        pending.setdefault(str(week), {})[role] = dict(
            order=orders[label], agent=agent_id, label=label, submitted_utc=now(),
            user_message=screen_line(label, s["states"][role], s["totals"][role] + s["states"][role]["cost"]))
        if len(pending[str(week)]) == 4:  # all four roles in: commit the week
            for r in ROLES:
                p = pending[str(week)][r]
                record = dict(kind="week", role=r, week=week, state=s["states"][r],
                              customer_demand=s["demand"][week - 1], user_message=p["user_message"],
                              reply_text=str(p["order"]), order=p["order"], valid=True, error=None,
                              usage={}, cost_usd=0.0, model_reported="claude-code-subagent",
                              agent_id=p["agent"], label=p["label"], submitted_utc=p["submitted_utc"])
                record["turn"] = len(s["turns"]) + 1
                append_jsonl(folder / "turns.jsonl", record)
                s["turns"].append(record)
            del pending[str(week)]
            info = s["info"]
            info.update(completed_weeks=week, updated_utc=now())
            write_json(folder / "chain.json", info)
        write_json(folder / "pending.json", pending)
    return f"Recorded week {due[0][2]['week']} orders: " + " ".join(f"{k}={v}" for k, v in orders.items()) + "."


def cmd_play(config, agent_id, orders_text=None, wait_seconds=90.0, poll=2.0) -> str:
    agent = _agent(config, agent_id)
    parts = []
    if orders_text is not None:
        with locked(config):
            parts.append(_submit(config, agent_id, agent, orders_text))
        if parts[0].startswith("NOT RECORDED"):
            _log(config, agent_id, "play", orders_text, parts[0])
            return parts[0]
    deadline = time.monotonic() + wait_seconds
    while True:
        with locked(config):
            due = awaiting(config, agent)
            over = all(chain_state(config, p["chain_id"])["game_over"] for p in agent["participants"])
        if due or over or time.monotonic() >= deadline:
            break
        time.sleep(poll)
    noun = participant_noun(config)
    cli = f"python simulate.py {config['experiment_arg']}"
    if over:
        parts.append(f"GAME OVER for all your {noun}s. Next run: {cli} quiz {agent_id}")
    elif due:
        week = due[0][2]["week"]
        lines = [screen_line(label, s["states"][agent["role"]],
                             s["totals"][agent["role"]] + s["states"][agent["role"]]["cost"]) for label, _, s in due]
        example = " ".join(f"{label}=<order>" for label, _, _ in due)
        parts += [f"SCREENS, week {week}:"] + lines + [
            f'Decide each {noun}\'s order, then run: {cli} play {agent_id} --orders "{example}"']
    else:
        parts.append(f"WAITING: your {noun}s' teammates have not finished this week yet. "
                     f"Run the same command again: {cli} play {agent_id}")
    output = "\n".join(parts)
    _log(config, agent_id, "play", orders_text, output)
    return output


def _parse_answers(text: str, labels: list, quiz: list, ask_seconds: bool) -> dict:
    n = len(quiz) + (1 if ask_seconds else 0)
    answers = {}
    for item in (text or "").split():
        if "=" not in item:
            raise ValueError(f"cannot read {item!r}; write LABEL=A,B,C" + (",SECONDS" if ask_seconds else ""))
        label, value = item.split("=", 1)
        label = label.strip().upper()
        values = [v.strip() for v in value.split(",")]
        if len(values) != n:
            raise ValueError(f"{label}: expected {n} comma-separated values, got {len(values)}")
        entry = {}
        for q, v in zip(quiz, values):
            if v.upper() not in q["choices"]:
                raise ValueError(f"{label}: {v!r} is not a choice for {q['question_id']}")
            entry[q["question_id"]] = v.upper()
        if ask_seconds:
            if not values[-1].isdigit():
                raise ValueError(f"{label}: seconds must be a whole number")
            entry[SECONDS_KEY] = int(values[-1])
        answers[label] = entry
    if sorted(answers) != sorted(labels):
        raise ValueError(f"give answers for each of {', '.join(labels)}")
    return answers


def cmd_quiz(config, agent_id, answers_text=None) -> str:
    agent = _agent(config, agent_id)
    quiz = prompts.load_quiz(config)
    ask_seconds = config["conditions"][agent["condition"]].get("fictional_seconds") is not None
    noun = participant_noun(config)
    cli = f"python simulate.py {config['experiment_arg']}"
    with locked(config):
        states = {p["label"]: chain_state(config, p["chain_id"]) for p in agent["participants"]}
        if not all(s["game_over"] for s in states.values()):
            output = f"The game is not over yet. Run: {cli} play {agent_id}"
            _log(config, agent_id, "quiz", answers_text, output)
            return output
        open_labels = [label for label, s in states.items() if agent["role"] not in s["quiz"]]
        if not open_labels:
            output = f"ALL DONE. Every one of your {noun}s has finished. Reply DONE."
        elif answers_text is None:
            lines = [f"The game is over. Each of your {noun}s now answers these untimed questions, "
                     f"on their own, as that {noun} would:"]
            for q in quiz:
                lines.append(f"{q['question_id']}. {q['question']}")
                lines += [f"   {k}. {v}" for k, v in sorted(q["choices"].items())]
            if ask_seconds:
                lines.append("seconds: How many seconds did you have to enter each weekly order?")
            fmt = "A,B,C" + (",SECONDS" if ask_seconds else "")
            example = " ".join(f"{label}=<answers>" for label in open_labels)
            lines.append(f'Answer for each {noun} in the order {", ".join(q["question_id"] for q in quiz)}'
                         + (", seconds" if ask_seconds else "") + f' (format LABEL={fmt}), then run: '
                         f'{cli} quiz {agent_id} --answers "{example}"')
            output = "\n".join(lines)
        else:
            try:
                answers = _parse_answers(answers_text, open_labels, quiz, ask_seconds)
            except ValueError as error:
                output = f"NOT RECORDED: {error}. Submit again."
                _log(config, agent_id, "quiz", answers_text, output)
                return output
            questions = cmd_quiz_text(quiz, ask_seconds)
            for label in open_labels:
                s = states[label]
                p = next(p for p in agent["participants"] if p["label"] == label)
                folder = runs(config) / p["chain_id"]
                record = dict(kind="quiz", role=agent["role"], week=None, user_message=questions,
                              reply_text=answers_text, answers=answers[label],
                              quiz_score=prompts.score_quiz(answers[label], quiz), valid=True, error=None,
                              usage={}, cost_usd=0.0, model_reported="claude-code-subagent",
                              agent_id=agent_id, label=label, submitted_utc=now(),
                              turn=len(s["turns"]) + 1)
                append_jsonl(folder / "turns.jsonl", record)
                s["turns"].append(record)
                s["quiz"][agent["role"]] = record
                info = s["info"]
                if all(r in s["quiz"] for r in ROLES):
                    info.update(status="complete", stop_reason="", completed_utc=now(),
                                quiz_scores={r: s["quiz"][r]["quiz_score"] for r in ROLES},
                                quiz_questions=len(quiz),
                                recalled_seconds={r: s["quiz"][r]["answers"].get(SECONDS_KEY) for r in ROLES})
                info["updated_utc"] = now()
                write_json(folder / "chain.json", info)
            output = f"Recorded. ALL DONE. Every one of your {noun}s has finished. Reply DONE."
    _log(config, agent_id, "quiz", answers_text, output)
    return output


def cmd_quiz_text(quiz, ask_seconds) -> str:
    return json.dumps([{k: q[k] for k in ("question_id", "question", "choices")} for q in quiz]
                      + ([{"question_id": SECONDS_KEY}] if ask_seconds else []), ensure_ascii=False)


def result_info(path: Path) -> dict:
    """Read chain metadata, recognizing a complete turn log if its final status write failed."""
    if not path.exists():
        return {}
    info = json.loads(path.read_text(encoding="utf-8"))
    if info.get("runner") != RUNNER or info.get("status") != "running":
        return info
    turns = read_jsonl(path.with_name("turns.jsonl"))
    weeks = info["weeks"]
    if len(turns) != (weeks + 1) * len(ROLES) or not all(t["valid"] for t in turns):
        return info
    orders = {(t["week"], t["role"]) for t in turns if t["kind"] == "week"}
    quizzes = {t["role"]: t for t in turns if t["kind"] == "quiz"}
    if orders != {(w, r) for w in range(1, weeks + 1) for r in ROLES} or set(quizzes) != set(ROLES):
        return info
    # This is a read-only summary of existing decisions. Never repair the raw files.
    return dict(info, status="complete", completed_weeks=weeks,
                quiz_scores={r: q["quiz_score"] for r, q in quizzes.items()},
                recalled_seconds={r: q["answers"].get(SECONDS_KEY) for r, q in quizzes.items()})


def status(config) -> list:
    rows = []
    agents = json.loads((runs(config) / "agents.json").read_text()) if (runs(config) / "agents.json").exists() else {}
    for chain in chain_list(config):
        path = runs(config) / chain["chain_id"] / "chain.json"
        info = result_info(path)
        rows.append(dict(chain_id=chain["chain_id"], status=info.get("status", "not set up"),
                         completed_weeks=info.get("completed_weeks", 0), weeks=config["weeks"],
                         squad=next((a["squad"] for a in agents.values()
                                     if any(p["chain_id"] == chain["chain_id"] for p in a["participants"])), "")))
    return rows


# ------------------------------------------------------------------- audit ----

def audit(config, transcripts_dir) -> dict:
    """Check Claude Code subagent transcripts: every tool call must be this experiment's
    `simulate.py brief|play|quiz <own agent id>` (optionally after `cd <repo> &&`), plus the final hand-back."""
    import re
    agents = json.loads((runs(config) / "agents.json").read_text())
    exp = config["experiment_arg"]
    report = {}
    for path in sorted(Path(transcripts_dir).expanduser().glob("agent-*.jsonl")):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        first = next((r["message"]["content"] for r in rows if r.get("type") == "user"), "")
        first = first if isinstance(first, str) else json.dumps(first)
        match = re.search(r"agent id is (\S+?)\.", first)
        if not match or match.group(1) not in agents or exp not in first:
            continue  # not a participant agent of this experiment
        agent_id = match.group(1)
        allowed = re.compile(r"^(cd \S+ && )?python simulate\.py " + re.escape(exp)
                             + r" (brief|play|quiz) " + re.escape(agent_id) + r"( |$)")
        calls = {}
        for r in rows:
            content = (r.get("message") or {}).get("content")
            if isinstance(content, list):
                for block in content:
                    if block.get("type") == "tool_use":
                        calls[block["id"]] = (block["name"], (block.get("input") or {}).get("command", ""))
        violations = [f"{name}: {command[:200]}" for name, command in calls.values()
                      if not (name == "SubagentHandback" or (name == "Bash" and allowed.match(command.strip())))]
        entry = report.setdefault(agent_id, dict(transcripts=0, tool_calls=0, violations=[]))
        entry["transcripts"] += 1
        entry["tool_calls"] += len(calls)
        entry["violations"] += violations
    missing = sorted(set(agents) - set(report))
    result = dict(checked_utc=now(), transcripts_dir=str(transcripts_dir), agents=report, agents_without_transcript=missing,
                  total_violations=sum(len(e["violations"]) for e in report.values()))
    write_json(runs(config) / "audit.json", result)
    return result
