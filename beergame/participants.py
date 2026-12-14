"""Participant mode: one model conversation per participant, four participants per chain.

Used when config.json has "mode": "participant_agents". Each participant:
  - is one fictional undergraduate with a persona (personas() below),
  - plays one role for the whole game,
  - sees only the transcripts of the videos their condition assigns, and only their own screen
    (the fields the owner's game introduction lists: no supply line). There is no information
    sharing: other roles' inventory, backorders, orders and costs are never shown or saved with them,
  - has its own conversation memory.

The four participants of a chain are asked in parallel each week; the engine then commits
their four orders together. The persona set depends only on the block's seed, so all four
conditions of a block have the same four personas in the same roles (matched blocks).

Saved per chain in <experiment>/runs/<chain_id>/:
    chain.json            settings, personas, status, progress
    system_prompts/       exact system prompt of each participant (<role>.md)
    turns.jsonl           one line per model call: role, week, state, message, reply, order, tokens, cost
    raw_responses.jsonl   full provider responses, for audit

Rules are the same as runner.py: the model chooses every order, an invalid reply stops the chain
as "failed" (kept as-is), an API error or the budget cap stops it as "stopped" (rerun resumes),
and resuming replays saved orders through a fresh engine and checks every state.
"""
from __future__ import annotations

import json
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import prompts
from .budget import BudgetExceeded
from .engine import MAX_ORDER, ROLES, BeerGame, demand_path
from .runner import ApiCallFailed, append_jsonl, now, read_jsonl, write_json

# ------------------------------------------------------------------ personas ----

YEARS = ("first-year", "second-year", "third-year", "fourth-year")
MAJORS = ("economics", "biology", "computer science", "psychology", "history", "mechanical engineering",
          "political science", "English", "mathematics", "business administration", "chemistry",
          "sociology", "nursing", "art history", "communication", "environmental science")
NUMBERS = ("are not very comfortable with numbers", "are reasonably comfortable with numbers",
           "are very comfortable with numbers")
ORGANIZATION = ("organized and careful", "relaxed and spontaneous")
UNCERTAINTY = ("usually stay calm when things are uncertain", "tend to get anxious when things are uncertain")
RISK = ("prefer to play it safe", "are comfortable taking chances")
GAMES = ("rarely play strategy or simulation games", "often play strategy or simulation games")
MOTIVE = ("signed up mainly for the participation payment", "signed up because the game sounded interesting")


def persona_traits(seed: int) -> dict:
    """Four undergraduate personas for one block, {role: traits}. Same seed -> same personas."""
    rng = random.Random(seed * 1000 + 17)
    keys = ("year", "major", "numbers", "organization", "uncertainty", "risk", "games", "motive")
    lists = (YEARS, MAJORS, NUMBERS, ORGANIZATION, UNCERTAINTY, RISK, GAMES, MOTIVE)
    return {role: {k: rng.choice(options) for k, options in zip(keys, lists)} for role in ROLES}


def persona_text(t: dict, person: str = "you", cohort: str = "undergraduate") -> str:
    """Render the same seeded traits in the participant's assigned background."""
    direct = person == "you"
    subject = "You" if direct else "They"
    if cohort == "undergraduate":
        identity = f"a {t['year']} undergraduate majoring in {t['major']}"
    elif cohort == "masters":
        identity = f"a master's student studying {t['major']}"
    elif cohort == "professional":
        identity = f"a supply-chain operations professional with an academic background in {t['major']}"
    else:
        raise ValueError(f"Unknown persona cohort: {cohort}")
    intro = f"You are {identity}" if direct else identity[0].upper() + identity[1:]
    experience = "have no supply-chain work experience"
    if cohort == "professional":
        experience = "have experience coordinating orders and deliveries at work"
    return (f"{intro}. {subject} {t['numbers']}. "
            f"{subject} are {t['organization']}, {subject.lower()} {t['uncertainty']}, and {subject.lower()} {t['risk']}. "
            f"{subject} {t['games']}, and {subject.lower()} {t['motive']}. "
            f"{subject} have never played the Beer Game and {experience}.")


def personas(seed: int) -> dict:
    """Four undergraduate personas for one block, {role: second-person text}."""
    return {role: persona_text(t) for role, t in persona_traits(seed).items()}


# ------------------------------------------------------------------- prompts ----

DISPLAY_NAME = {"retailer": "retailer", "wholesaler": "wholesaler", "distributor": "distributor",
                "factory": "brewery"}
ROLE_TEXT = {
    "retailer": "You are the retailer. Your customers are the people who buy beer. "
                "You order beer from the wholesaler.",
    "wholesaler": "You are the wholesaler. Your customer is the retailer. You order beer from the distributor.",
    "distributor": "You are the distributor. Your customer is the wholesaler. You order beer from the brewery.",
    "factory": "You are the brewery. Your customer is the distributor. You make the beer: "
               "your order is the number of cases you decide to brew, and your incoming delivery "
               "is the beer that finished brewing this week.",
}
ORDER_FROM = {"retailer": "to order from the wholesaler", "wholesaler": "to order from the distributor",
              "distributor": "to order from the brewery", "factory": "to brew"}

ORDER_SCHEMA = {"type": "object", "properties": {"order": {"type": "integer"}},
                "required": ["order"], "additionalProperties": False}
SECONDS_KEY = "seconds_per_decision"


def system_prompt(config: dict, condition: dict, role: str, persona: str) -> str:
    videos = "\n\n".join(f"## Video {i}: {v['title']}\n\n{prompts.read_text(v['file'])}"
                         for i, v in enumerate(condition["videos"], start=1))
    allowance = ""
    if condition.get("fictional_seconds") is not None:
        allowance = prompts.read_text(config["prompts"]["time_allowance"]).replace(
            "{seconds}", str(condition["fictional_seconds"]))
    text = prompts.read_text(config["prompts"]["instructions"])
    for key, value in (("{videos}", videos), ("{persona}", persona), ("{role}", ROLE_TEXT[role]),
                       ("{time_allowance}", allowance), ("{order_from}", ORDER_FROM[role])):
        text = text.replace(key, value)
    return text.replace("\n\n\n\n", "\n\n").strip() + "\n"


def week_message(state: dict, total_cost: float) -> str:
    """One participant's screen. Never shows the supply line, other roles, future demand or weeks left."""
    display = {
        "week": state["week"],
        "role": DISPLAY_NAME[state["role"]],
        "customer_orders": state["demand"],
        "incoming_delivery": state["received"],
        "outgoing_delivery": state["shipped"],
        "inventory": state["inventory"],
        "backorders": state["backlog"],
        "cost_this_week": state["cost"],
        "total_cost_so_far": total_cost,
        "reply_format": '{"order": whole number, 0 or more}',
    }
    return json.dumps(display, ensure_ascii=False)


def parse_order(text: str) -> int:
    data = prompts._json_object(text)
    if set(data) != {"order"}:
        raise ValueError(f"expected exactly the key 'order', got {sorted(data)}")
    q = data["order"]
    if type(q) is not int or not 0 <= q <= MAX_ORDER:
        raise ValueError(f"order must be a whole number from 0 to {MAX_ORDER}, got {q!r}")
    return q


def quiz_schema(quiz: list, ask_seconds: bool) -> dict:
    properties = {q["question_id"]: {"type": "string", "enum": sorted(q["choices"])} for q in quiz}
    if ask_seconds:
        properties[SECONDS_KEY] = {"type": "integer"}
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def quiz_message(quiz: list, ask_seconds: bool) -> str:
    """Questions only. Correct answers are never shown."""
    display = {
        "task": "The game is over. Answer each untimed multiple-choice question with one choice letter.",
        "questions": [{"question_id": q["question_id"], "question": q["question"],
                       "choices": q["choices"]} for q in quiz],
    }
    if ask_seconds:
        display["also_report"] = f"{SECONDS_KEY}: how many seconds you had to enter each weekly order."
    display["reply_format"] = "JSON object mapping each question_id to a letter" + (
        f", plus {SECONDS_KEY}" if ask_seconds else "")
    return json.dumps(display, ensure_ascii=False)


def parse_quiz(text: str, quiz: list, ask_seconds: bool) -> dict:
    data = prompts._json_object(text)
    expected = {q["question_id"] for q in quiz} | ({SECONDS_KEY} if ask_seconds else set())
    if set(data) != expected:
        raise ValueError(f"expected keys {sorted(expected)}, got {sorted(data)}")
    for q in quiz:
        if data[q["question_id"]] not in q["choices"]:
            raise ValueError(f"invalid choice for {q['question_id']}: {data[q['question_id']]!r}")
    if ask_seconds and type(data[SECONDS_KEY]) is not int:
        raise ValueError(f"{SECONDS_KEY} must be a whole number")
    return data


# ---------------------------------------------------------------- one chain ----

def run_chain(config: dict, chain: dict, agent, budget, folder, live: bool, log=print) -> str:
    condition = config["conditions"][chain["condition"]]
    people = personas(chain["seed"])
    systems = {role: system_prompt(config, condition, role, people[role]) for role in ROLES}
    hashes = {role: prompts.sha256(systems[role]) for role in ROLES}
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
        if (info["system_prompt_sha256"] != hashes or info["agent"] != agent_settings
                or info["memory"] != config["memory"]):
            raise RuntimeError(f"{chain['chain_id']}: prompt, agent or memory settings changed since this "
                               "chain started. Do not mix settings within a chain; use a new experiment folder.")
    else:
        info = dict(chain, mode="participant_agents", condition_settings=condition, weeks=config["weeks"],
                    demand=config["demand"], memory=config["memory"], agent=agent_settings,
                    synthetic=not live, personas=people, system_prompt_sha256=hashes,
                    status="running", completed_weeks=0, cost_usd=0.0, created_utc=now())
        (folder / "system_prompts").mkdir(exist_ok=True)
        for role in ROLES:
            (folder / "system_prompts" / f"{role}.md").write_text(systems[role], encoding="utf-8")
        write_json(info_path, info)

    demand = demand_path(chain["seed"], config["weeks"], config["demand"])
    quiz = prompts.load_quiz(config)
    ask_seconds = condition.get("fictional_seconds") is not None
    lock = threading.Lock()

    # Saved turns, and each participant's conversation rebuilt from its own turns in order.
    turns = read_jsonl(turns_path)
    conversations = {role: [] for role in ROLES}
    saved_weeks, saved_quiz = {}, {}
    for turn in turns:
        conversations[turn["role"]] += [dict(role="user", content=turn["user_message"]),
                                        dict(role="assistant", content=turn["reply_text"])]
        if turn["kind"] == "week":
            saved_weeks.setdefault(turn["week"], {})[turn["role"]] = turn
        else:
            saved_quiz[turn["role"]] = turn

    def save(**changes):
        with lock:
            info.update(changes, updated_utc=now())
            write_json(info_path, info)

    def ask(role, kind, week, user_message, schema, name):
        """One model call for one participant. Returns the turn record (not yet saved)."""
        convo = (conversations[role] if config["memory"] == "full_conversation" else []) + \
            [dict(role="user", content=user_message)]
        reserve = budget.worst_case(len(systems[role]) + sum(len(m["content"]) for m in convo),
                                    config["agent"]["max_output_tokens"])
        budget.reserve(reserve)
        started, clock = now(), time.monotonic()
        entry = dict(chain_id=chain["chain_id"], role=role, week=week, kind=kind)
        try:
            reply = agent.reply(systems[role], convo, schema, name)
        except Exception as error:
            budget.settle(reserve, dict(entry, status="api_error", error=repr(error)))
            raise ApiCallFailed(f"{type(error).__name__}: {error}") from error
        cost = budget.settle(reserve, dict(entry, status="ok", model=reply.model, usage=reply.usage))
        with lock:
            append_jsonl(folder / "raw_responses.jsonl",
                         dict(role=role, week=week, kind=kind, response=reply.raw))
        return dict(kind=kind, role=role, week=week, user_message=user_message, reply_text=reply.text,
                    usage=reply.usage, cost_usd=cost, model_reported=reply.model,
                    stop_reason=reply.stop_reason, started_utc=started,
                    elapsed_s=round(time.monotonic() - clock, 3))

    def keep(record):
        """Save a finished call: turns.jsonl, the participant's memory and the chain's running cost."""
        with lock:
            record["turn"] = len(turns) + 1
            append_jsonl(turns_path, record)
            turns.append(record)
            conversations[record["role"]] += [dict(role="user", content=record["user_message"]),
                                              dict(role="assistant", content=record["reply_text"])]
            info["cost_usd"] = round(info["cost_usd"] + record["cost_usd"], 6)
            info["updated_utc"] = now()
            write_json(info_path, info)

    def in_parallel(roles, work):
        """Run work(role) for each role at once; return records; re-raise the first stop error."""
        records, errors = [], []
        with ThreadPoolExecutor(max_workers=len(roles)) as pool:
            for future in [pool.submit(work, role) for role in roles]:
                try:
                    records.append(future.result())
                except (BudgetExceeded, ApiCallFailed) as error:
                    errors.append(error)
        if errors:
            raise errors[0]
        return records

    game, totals = BeerGame(), {role: 0.0 for role in ROLES}
    try:
        while game.week < config["weeks"]:
            week = game.week + 1
            # No information sharing: each record keeps only that participant's own state.
            states = {s["role"]: {k: v for k, v in s.items() if k != "shared_inventory"}
                      for s in game.observe(demand[week - 1])}
            saved = saved_weeks.setdefault(week, {})
            for role, record in saved.items():
                if record["state"] != states[role]:
                    raise RuntimeError(f"{chain['chain_id']}: replay of week {week} ({role}) "
                                       "does not match saved state")
            missing = [role for role in ROLES if role not in saved]

            def week_call(role):
                message = week_message(states[role], totals[role] + states[role]["cost"])
                record = ask(role, "week", week, message, ORDER_SCHEMA, "beer_game_order")
                record.update(customer_demand=demand[week - 1], state=states[role])
                try:
                    record.update(order=parse_order(record["reply_text"]), valid=True, error=None)
                except ValueError as error:
                    record.update(order=None, valid=False, error=str(error))
                keep(record)
                return record

            if missing:
                for record in in_parallel(missing, week_call):
                    saved[record["role"]] = record
            invalid = [role for role in ROLES if not saved[role]["valid"]]
            if invalid:
                reason = f"week {week}: invalid reply from {invalid[0]}: {saved[invalid[0]]['error']}"
                save(status="failed", stop_reason=reason)
                log(f"{chain['chain_id']}: FAILED ({reason})")
                return "failed"
            for role in ROLES:
                totals[role] += states[role]["cost"]
            game.commit([saved[role]["order"] for role in ROLES])
            if missing:
                save(completed_weeks=week)
                log(f"{chain['chain_id']}: week {week}/{config['weeks']} orders "
                    f"{[saved[role]['order'] for role in ROLES]}")

        if quiz:
            def quiz_call(role):
                record = ask(role, "quiz", None, quiz_message(quiz, ask_seconds),
                             quiz_schema(quiz, ask_seconds), "beer_game_quiz")
                try:
                    answers = parse_quiz(record["reply_text"], quiz, ask_seconds)
                    record.update(answers=answers, quiz_score=prompts.score_quiz(answers, quiz),
                                  valid=True, error=None)
                except ValueError as error:
                    record.update(answers=None, quiz_score=None, valid=False, error=str(error))
                keep(record)
                return record

            missing = [role for role in ROLES if role not in saved_quiz]
            if missing:
                for record in in_parallel(missing, quiz_call):
                    saved_quiz[record["role"]] = record
            save(quiz_scores={role: saved_quiz[role]["quiz_score"] for role in ROLES},
                 quiz_questions=len(quiz),
                 recalled_seconds={role: (saved_quiz[role]["answers"] or {}).get(SECONDS_KEY)
                                   for role in ROLES})
    except (BudgetExceeded, ApiCallFailed) as error:
        save(status="stopped", stop_reason=str(error))
        log(f"{chain['chain_id']}: STOPPED ({error}). Rerun the same command to resume.")
        return "stopped"

    save(status="complete", stop_reason="", completed_utc=now())
    log(f"{chain['chain_id']}: complete")
    return "complete"
