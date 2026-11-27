"""Hard spending cap for live API runs.

Every call (successful, invalid or failed) is appended to runs/spend_ledger.jsonl.
Before each call we reserve a conservative worst-case cost; the call is refused
if spent + reserved + this reservation would exceed the experiment's budget_usd.
The ledger is never reset: restarting a run keeps counting previous spending.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path


class BudgetExceeded(RuntimeError):
    pass


def call_cost(usage: dict, prices: dict) -> float:
    """USD for one call. prices are USD per million tokens."""
    uncached = usage["input_tokens"] - usage["cached_input_tokens"] - usage["cache_write_tokens"]
    cache_write_price = prices.get("cache_write") or prices["input"] * 1.25
    return (uncached * prices["input"]
            + usage["cached_input_tokens"] * prices["cached_input"]
            + usage["cache_write_tokens"] * cache_write_price
            + usage["output_tokens"] * prices["output"]) / 1e6


class Budget:
    def __init__(self, ledger_path: Path, cap_usd: float, prices: dict):
        self.path = Path(ledger_path)
        self.cap = float(cap_usd)
        self.prices = prices
        self.lock = threading.Lock()
        self.reserved = 0.0
        self.spent = 0.0
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.spent += json.loads(line)["cost_usd"]

    def worst_case(self, prompt_chars: int, max_output_tokens: int) -> float:
        # ~3 characters per token for JSON-heavy prompts is deliberately pessimistic.
        return (prompt_chars / 3 * self.prices["input"] + max_output_tokens * self.prices["output"]) / 1e6

    def reserve(self, amount: float) -> None:
        with self.lock:
            if self.spent + self.reserved + amount > self.cap:
                raise BudgetExceeded(
                    f"Budget cap ${self.cap:.2f} reached: spent ${self.spent:.4f}, "
                    f"in flight ${self.reserved:.4f}, next call could cost up to ${amount:.4f}. "
                    "Raise budget_usd in config.json only with the project owner's approval.")
            self.reserved += amount

    def settle(self, reserved: float, entry: dict) -> float:
        """Release a reservation and record what the call actually cost.

        If the call failed and usage is unknown, the worst-case reservation is
        recorded as spent (conservative: a timed-out request may still be billed).
        """
        if entry.get("usage"):
            cost, estimated = call_cost(entry["usage"], self.prices), False
        else:
            cost, estimated = reserved, True
        entry = dict(entry, cost_usd=cost, cost_is_worst_case_estimate=estimated,
                     utc=datetime.now(timezone.utc).isoformat())
        with self.lock:
            self.reserved -= reserved
            self.spent += cost
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(entry) + "\n")
        return cost
