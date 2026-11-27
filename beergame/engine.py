"""Beer Game physics. Python computes stock, shipments and costs; it never chooses orders.

Four roles in a line: customer -> retailer -> wholesaler -> distributor -> factory.
Units are cases, periods are weeks. Identical to the engine used in the old
repository's Experiment 14 (verified by tests/test_engine.py).

Order of events in one week:
  1. observe(customer_demand):
       - each role receives the shipment that was due this week
       - each role ships what it can of (backlog + this week's incoming order)
       - the unfilled remainder becomes backlog
       - the state shown to the decision maker is returned
  2. commit(orders):
       - the four new orders are placed
       - an order reaches the upstream role as demand next week
       - shipments take two weeks to arrive; factory production takes three weeks
"""
from __future__ import annotations

import random

ROLES = ("retailer", "wholesaler", "distributor", "factory")
HOLDING_COST = 0.5   # per case in stock per week
BACKLOG_COST = 1.0   # per unfilled case per week
START_INVENTORY = 12
START_FLOW = 4       # every pipeline slot starts with 4 cases
MAX_ORDER = 100_000  # technical validity guard only; never shown to the model

STUDENT_PROFILES = (
    "Organized and emotionally steady in ordinary coursework.",
    "Organized and concerned by uncertainty in ordinary coursework.",
    "Flexible and emotionally steady in ordinary coursework.",
    "Flexible and concerned by uncertainty in ordinary coursework.",
)


class BeerGame:
    def __init__(self):
        self.week = 0
        self.inventory = [START_INVENTORY] * 4
        self.backlog = [0] * 4
        # Cases on their way to each role, front of the list arrives next.
        # Retailer/wholesaler/distributor: 2-week shipping. Factory: 3-week production.
        self.arriving = [[START_FLOW] * 2 for _ in range(3)] + [[START_FLOW] * 3]
        # Orders placed last week by retailer, wholesaler, distributor (= upstream demand this week).
        self.last_orders = [START_FLOW] * 3
        # Supply line: everything ordered but not yet received, per role.
        self.supply_line = [3 * START_FLOW] * 4
        self.waiting_for_orders = False

    def observe(self, customer_demand: int) -> list:
        """Advance to the next week and return the four role states (before orders)."""
        if self.waiting_for_orders:
            raise RuntimeError("commit() this week's orders before observing the next week")
        _check_quantity(customer_demand, "customer demand")
        self.week += 1
        received = [queue.pop(0) for queue in self.arriving]
        demand = [customer_demand] + self.last_orders
        shipped = []
        for i in range(4):
            self.inventory[i] += received[i]
            self.supply_line[i] -= received[i]
            owed = self.backlog[i] + demand[i]
            ship = min(self.inventory[i], owed)
            self.inventory[i] -= ship
            self.backlog[i] = owed - ship
            shipped.append(ship)
        for i in range(3):  # what each upstream role ships travels down to its customer
            self.arriving[i].append(shipped[i + 1])
        self.waiting_for_orders = True
        shared = dict(zip(ROLES, self.inventory))
        return [dict(week=self.week, role=role, demand=demand[i], received=received[i],
                     shipped=shipped[i], inventory=self.inventory[i], backlog=self.backlog[i],
                     net_inventory=self.inventory[i] - self.backlog[i],
                     supply_line=self.supply_line[i],
                     cost=HOLDING_COST * self.inventory[i] + BACKLOG_COST * self.backlog[i],
                     shared_inventory=dict(shared))
                for i, role in enumerate(ROLES)]

    def commit(self, orders: list) -> None:
        """Place the four orders [retailer, wholesaler, distributor, factory]."""
        if not self.waiting_for_orders:
            raise RuntimeError("observe() a week before committing orders")
        if not isinstance(orders, list) or len(orders) != 4:
            raise ValueError("exactly four orders are required")
        for order in orders:
            _check_quantity(order, "order")
        self.supply_line = [s + q for s, q in zip(self.supply_line, orders)]
        self.last_orders = list(orders[:3])
        self.arriving[3].append(orders[3])  # factory starts production
        self.waiting_for_orders = False
        # Conservation check: a role's supply line is exactly what is in transit to it,
        # what its supplier still owes it, and the order it just placed.
        for i in range(3):
            assert self.supply_line[i] == sum(self.arriving[i]) + self.backlog[i + 1] + orders[i]
        assert self.supply_line[3] == sum(self.arriving[3])


def _check_quantity(value, name):
    if type(value) is not int or not 0 <= value <= MAX_ORDER:
        raise ValueError(f"{name} must be an integer from 0 to {MAX_ORDER}, got {value!r}")


def demand_path(seed: int, weeks: int, spec: dict) -> list:
    """Customer demand for every week. Same seed -> same path (matched blocks).

    spec examples:
      {"type": "uniform", "low": 0, "high": 8}             # Experiment 14 default
      {"type": "step", "before": 4, "after": 8, "change_week": 5}  # classic Sterman demand
    """
    if spec["type"] == "uniform":
        rng = random.Random(seed)
        return [rng.randint(spec["low"], spec["high"]) for _ in range(weeks)]
    if spec["type"] == "step":
        return [spec["before"] if w < spec["change_week"] else spec["after"]
                for w in range(1, weeks + 1)]
    raise ValueError("unknown demand type: " + str(spec["type"]))


def student_profiles(seed: int) -> dict:
    """Assign the four student profiles to roles, shuffled by seed (as in Experiment 14)."""
    ids = [0, 1, 2, 3]
    random.Random(seed + 7331).shuffle(ids)
    return {role: STUDENT_PROFILES[ids[i]] for i, role in enumerate(ROLES)}
