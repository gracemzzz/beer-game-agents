"""Load and check an experiment's config.json, and list the chains it defines.

A chain = one block (seed -> demand path and student profiles) x one condition.
Conditions in the same block share the demand path, so they are matched.
"""
from __future__ import annotations

import json
from pathlib import Path

from .prompts import REPO

MEMORY_MODES = ("full_conversation", "current_week_only")


def load_config(experiment_dir) -> dict:
    experiment_dir = Path(experiment_dir).resolve()
    path = experiment_dir / "config.json"
    if not path.exists():
        raise FileNotFoundError(f"No config.json in {experiment_dir}")
    config = json.loads(path.read_text(encoding="utf-8"))
    config["experiment_dir"] = str(experiment_dir)
    config.setdefault("memory", "full_conversation")
    config.setdefault("analysis", {})
    config["analysis"].setdefault("fit_weeks", 22)
    config["analysis"].setdefault("comparisons", [])
    check_config(config)
    return config


def check_config(config: dict) -> None:
    def need(condition, message):
        if not condition:
            raise ValueError("config.json: " + message)

    need(isinstance(config.get("weeks"), int) and config["weeks"] >= 1, "weeks must be a positive integer")
    need(config.get("demand", {}).get("type") in ("uniform", "step"), "demand.type must be uniform or step")
    blocks = config.get("blocks", {})
    need(isinstance(blocks.get("count"), int) and blocks["count"] >= 1, "blocks.count must be >= 1")
    need(isinstance(blocks.get("first_seed"), int), "blocks.first_seed must be an integer")
    need(config["memory"] in MEMORY_MODES, f"memory must be one of {MEMORY_MODES}")
    need(isinstance(config.get("conditions"), dict) and config["conditions"], "conditions must be a non-empty object")
    for name, condition in config["conditions"].items():
        need(name.isalnum(), f"condition name {name!r} must be letters/digits only")
        seconds = condition.get("fictional_seconds")
        need(seconds is None or (isinstance(seconds, int) and seconds > 0),
             f"conditions.{name}.fictional_seconds must be a positive integer or null")
        if condition.get("reading"):
            need((REPO / condition["reading"]).exists(), f"reading file not found: {condition['reading']}")
    for key in ("instructions", "time_allowance"):
        need((REPO / config["prompts"][key]).exists(), f"prompts.{key} file not found")
    agent = config.get("agent", {})
    need(agent.get("provider") in ("openai", "anthropic"), "agent.provider must be openai or anthropic")
    need(isinstance(agent.get("model"), str) and agent["model"], "agent.model is required")
    need(isinstance(agent.get("max_output_tokens"), int), "agent.max_output_tokens must be an integer")
    for a, b in config["analysis"]["comparisons"]:
        need(a in config["conditions"] and b in config["conditions"], f"unknown condition in comparison {a} - {b}")


def check_live_ready(config: dict) -> None:
    """Extra checks before spending money."""
    prices = config["agent"].get("price_usd_per_million_tokens") or {}
    missing = [k for k in ("input", "cached_input", "output") if not isinstance(prices.get(k), (int, float))]
    if missing:
        raise ValueError("Live run refused: fill in agent.price_usd_per_million_tokens "
                         f"({', '.join(missing)}) from the provider's current price page.")
    budget = config.get("budget_usd")
    if not isinstance(budget, (int, float)) or budget <= 0:
        raise ValueError("Live run refused: set a positive budget_usd (hard cap for this experiment).")


def chain_list(config: dict) -> list:
    """All chains in run order: block by block, conditions in config order."""
    chains = []
    for b in range(config["blocks"]["count"]):
        block_id = f"b{b + 1:02d}"
        seed = config["blocks"]["first_seed"] + b
        for name, condition in config["conditions"].items():
            chains.append(dict(chain_id=f"{block_id}_{name}", block_id=block_id, seed=seed,
                               condition=name, condition_label=condition.get("label", name)))
    return chains
