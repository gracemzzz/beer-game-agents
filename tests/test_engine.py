import csv
import random
from pathlib import Path

import pytest

from beergame.engine import ROLES, BeerGame, demand_path, student_profiles

FIXTURE = Path(__file__).parent / "fixtures" / "exp14_c3m001_A.csv"


def test_reproduces_old_experiment_14_chain_exactly():
    """Replaying a real Experiment 14 chain (block c3m001, arm A) gives identical states."""
    rows = list(csv.DictReader(FIXTURE.open()))
    game = BeerGame()
    for week in range(1, 25):
        saved = sorted((r for r in rows if int(r["week"]) == week), key=lambda r: ROLES.index(r["role"]))
        states = game.observe(int(saved[0]["customer_demand"]))
        for state, row in zip(states, saved):
            for key in ("demand", "received", "shipped", "inventory", "backlog", "net_inventory", "supply_line"):
                assert state[key] == int(row[key]), (week, row["role"], key)
            assert state["cost"] == float(row["cost"])
        game.commit([int(r["order"]) for r in saved])
    assert sum(float(r["cost"]) for r in rows) == 592.0


def test_seed_reproduces_experiment_14_demand_and_profiles():
    rows = list(csv.DictReader(FIXTURE.open()))
    demand = [int(r["customer_demand"]) for r in rows if r["role"] == "retailer"]
    assert demand_path(1450001, 24, {"type": "uniform", "low": 0, "high": 8}) == demand
    profiles = student_profiles(1450001)  # Experiment 14 recorded profile_ids [1, 0, 2, 3]
    assert profiles["retailer"].startswith("Organized and concerned")
    assert profiles["wholesaler"].startswith("Organized and emotionally steady")


def test_conservation_under_random_orders():
    rng = random.Random(1)
    game = BeerGame()
    for _ in range(200):
        game.observe(rng.randint(0, 20))
        game.commit([rng.randint(0, 30) for _ in range(4)])  # commit() asserts conservation


def test_first_week_with_steady_flow():
    states = BeerGame().observe(4)
    for s in states:
        assert (s["inventory"], s["backlog"], s["received"], s["shipped"], s["supply_line"]) == (12, 0, 4, 4, 8)


def test_rejects_bad_orders_and_wrong_order_of_calls():
    game = BeerGame()
    with pytest.raises(RuntimeError):
        game.commit([4, 4, 4, 4])
    game.observe(4)
    with pytest.raises(RuntimeError):
        game.observe(4)
    for bad in ([4, 4, 4], [4, 4, 4, -1], [4, 4, 4, 4.0], [4, 4, 4, True]):
        with pytest.raises(ValueError):
            game.commit(bad)


def test_step_demand():
    assert demand_path(0, 6, {"type": "step", "before": 4, "after": 8, "change_week": 5}) == [4, 4, 4, 4, 8, 8]
