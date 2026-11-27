"""Everything the model sees: the system prompt, weekly messages and the quiz.

The exact text sent each turn is saved in the chain's turns.jsonl, so this file
can change later without losing what earlier runs actually showed.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .engine import ROLES

REPO = Path(__file__).resolve().parents[1]

ORDER_SCHEMA = {
    "type": "object",
    "properties": {role: {"type": "integer"} for role in ROLES},
    "required": list(ROLES),
    "additionalProperties": False,
}


def read_text(path: str) -> str:
    return (REPO / path).read_text(encoding="utf-8").strip()


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def system_prompt(config: dict, condition: dict) -> str:
    """Common instructions + fictional time allowance + assigned reading."""
    parts = [read_text(config["prompts"]["instructions"])]
    if condition.get("fictional_seconds") is not None:
        allowance = read_text(config["prompts"]["time_allowance"])
        parts.append(allowance.replace("{seconds}", str(condition["fictional_seconds"])))
    if condition.get("reading"):
        parts.append("# Classroom reading\n\n" + read_text(condition["reading"]))
    return "\n\n".join(parts) + "\n"


def week_message(states: list, students: dict, history: list) -> str:
    """The weekly display. Never contains future demand or the number of weeks left.

    states  : the four role dicts returned by BeerGame.observe()
    students: {role: profile text}
    history : earlier weeks, each {"week", "customer_demand", "orders": {role: q}}
    """
    roles = [{k: s[k] for k in ("role", "demand", "received", "shipped", "inventory",
                                 "backlog", "supply_line", "cost")} for s in states]
    display = {
        "week": states[0]["week"],
        "students": students,
        "roles": roles,
        "shared_inventory": states[0]["shared_inventory"],
        "recent_history": history[-4:],
        "reply_format": 'JSON object with one integer order per role: '
                        '{"retailer": _, "wholesaler": _, "distributor": _, "factory": _}',
    }
    return json.dumps(display, ensure_ascii=False)


def parse_orders(text: str) -> list:
    """Return [retailer, wholesaler, distributor, factory] or raise ValueError."""
    data = _json_object(text)
    if set(data) != set(ROLES):
        raise ValueError(f"expected exactly the keys {list(ROLES)}, got {sorted(data)}")
    orders = [data[role] for role in ROLES]
    for q in orders:
        if type(q) is not int or q < 0:
            raise ValueError(f"orders must be nonnegative integers, got {q!r}")
    return orders


# ---------------------------------------------------------------- quiz ----

def load_quiz(config: dict) -> list:
    path = config["prompts"].get("quiz")
    return json.loads(read_text(path)) if path else []


def quiz_schema(quiz: list, ask_seconds: bool) -> dict:
    properties = {q["question_id"]: {"type": "string", "enum": sorted(q["choices"])} for q in quiz}
    if ask_seconds:
        properties["fictional_student_seconds"] = {"type": "integer"}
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
        display["also_report"] = ("fictional_student_seconds: the number of seconds the fictional "
                                  "students were told they had per weekly game decision.")
    display["reply_format"] = "JSON object mapping each question_id to a letter" + (
        ", plus fictional_student_seconds" if ask_seconds else "")
    return json.dumps(display, ensure_ascii=False)


def parse_quiz(text: str, quiz: list, ask_seconds: bool) -> dict:
    data = _json_object(text)
    expected = {q["question_id"] for q in quiz} | ({"fictional_student_seconds"} if ask_seconds else set())
    if set(data) != expected:
        raise ValueError(f"expected keys {sorted(expected)}, got {sorted(data)}")
    for q in quiz:
        if data[q["question_id"]] not in q["choices"]:
            raise ValueError(f"invalid choice for {q['question_id']}: {data[q['question_id']]!r}")
    return data


def score_quiz(answers: dict, quiz: list) -> int:
    return sum(answers.get(q["question_id"]) == q["correct_answer"] for q in quiz)


def _json_object(text: str) -> dict:
    """Parse a JSON object. Tolerates surrounding prose or code fences, nothing else."""
    text = (text or "").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("reply contains no JSON object") from None
        try:
            data = json.loads(text[start:end + 1])
        except json.JSONDecodeError as error:
            raise ValueError(f"reply is not valid JSON: {error}") from None
    if not isinstance(data, dict):
        raise ValueError("reply must be a JSON object")
    return data
