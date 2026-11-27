# Beer Game Agents

LLM agents play the four-role **Beer Game** supply-chain simulation through the OpenAI or Anthropic API. Each experiment compares conditions, for example fictional student time pressure, and measures costs, bullwhip and pipeline underweighting.

This is a fresh, simplified successor to [gracemzzz/beer-game-experiment](https://github.com/gracemzzz/beer-game-experiment). The game engine and analysis reproduce that repo's Experiment 14 and 16 numbers exactly; the tests check this.

**AI agents working here:** read [AGENTS.md](AGENTS.md) and [HANDOFF.md](HANDOFF.md) first.

## Quick start (no API key, no cost)

Requires Python 3.10+ (3.9 works for everything except the Anthropic SDK).

```bash
python -m venv .venv && source .venv/bin/activate     # or: conda create -n beergame python=3.11
pip install -r requirements.txt

python -m pytest -q                                          # 21 tests, ~5 s
python run.py experiments/01_time_pressure_pilot             # plays all chains with the offline mock agent
python analyze.py experiments/01_time_pressure_pilot --mock  # tables + SUMMARY.md in results_mock/
```

The mock agent follows a fixed rule. Its data is **synthetic** and only checks that everything runs. Mock results are not committed to git.

## Run a real experiment

1. Put your key in the environment (never in a file):
   `export OPENAI_API_KEY=...` or `export ANTHROPIC_API_KEY=...`
2. Open the experiment's `config.json`. Confirm the model, fill in `price_usd_per_million_tokens` from the provider's price page, and set `budget_usd`, the hard spending cap.
3. Run one chain first and check its cost:
   ```bash
   python run.py experiments/01_time_pressure_pilot --live --chains b01_A
   python run.py experiments/01_time_pressure_pilot --live --status
   ```
4. Run the rest. Rerunning the same command resumes stopped chains and skips finished ones.
   ```bash
   python run.py experiments/01_time_pressure_pilot --live
   python analyze.py experiments/01_time_pressure_pilot
   ```

Live runs refuse to start without prices and a budget. They stop when the next call could exceed the budget.

## How it works

```text
config.json ──► chain list (blocks × conditions)
                    │
for each week:  engine.observe(demand) ──► prompts.week_message ──► agent.reply ──► prompts.parse_orders ──► engine.commit(orders)
                    │                                                    │
                    └── every turn saved to runs/<chain>/turns.jsonl ◄───┘   cost ──► runs/spend_ledger.jsonl
after week N:   quiz (optional) ──► chain.json status = complete
analyze.py:     runs/ ──► results/ (weekly.csv, role_fits.csv, chains.csv, conditions.csv, comparisons.csv, SUMMARY.md)
```

- A **chain** is one model conversation that plays all four roles (retailer, wholesaler, distributor, factory) for N weeks.
- A **block** is one seed. The seed fixes the customer demand path and the student profiles. All conditions in a block share them, so they are matched.
- The model chooses every order. An invalid reply stops the chain (`failed`); orders are never filled in. API errors and the budget cap pause it (`stopped`); rerun to resume.

## Repository map

| Path | What it is |
|---|---|
| `run.py`, `analyze.py` | The two commands you run |
| `beergame/engine.py` | Game physics: shipments, backlog, costs |
| `beergame/config.py` | Reads `config.json`, lists chains |
| `beergame/prompts.py` | What the model sees each week; reply parsing |
| `beergame/agents.py` | Mock, OpenAI and Anthropic backends |
| `beergame/budget.py` | Spending ledger and hard cap |
| `beergame/runner.py` | Plays chains, saves every turn, resumes |
| `beergame/analysis.py` | Outcomes, G regressions, matched comparisons |
| `prompts/` | Instruction, time-allowance and reading texts, plus the quiz ([guide](prompts/README.md)) |
| `experiments/NN_name/` | One folder per experiment: `config.json`, `README.md`, `runs/`, `results/` ([guide](experiments/README.md)) |
| `tests/` | `python -m pytest -q` |

## The game

| Rule | Value |
|---|---|
| Roles | retailer → wholesaler → distributor → factory |
| Start | 12 cases in stock per role, 4 cases in every pipeline slot |
| Delays | order reaches the supplier next week; shipping 2 weeks; factory production 3 weeks |
| Costs | 0.5 per case in stock per week; 1.0 per unfilled (backlogged) case per week |
| Information | each role sees its own state, everyone's inventory, and recent orders |
| Customer demand | set per experiment, for example uniform 0–8 per week |

## Outcomes

Per chain: total, holding and backlog cost; order variance; bullwhip ratio; share of zero orders; and the pipeline underweighting gap **G**. G comes from the Croson & Donohue (2006) Eq. 6 regression, fitted by OLS and Tobit: G = b_pipeline − b_inventory, and G > 0 means a case on order counts for less than a case in stock. Conditions are compared within blocks using paired differences, t confidence intervals and an exact sign-flip test. Exact definitions are at the top of [beergame/analysis.py](beergame/analysis.py).

## Example agent settings

OpenAI (Responses API):

```json
"agent": {"provider": "openai", "model": "gpt-6-luna", "max_output_tokens": 16000,
          "options": {"reasoning": {"effort": "low"}},
          "price_usd_per_million_tokens": {"input": 0.10, "cached_input": 0.01, "output": 0.50}}
```

Anthropic (Messages API, automatic prompt caching):

```json
"agent": {"provider": "anthropic", "model": "claude-opus-5-5", "max_output_tokens": 16000,
          "options": {"output_config": {"effort": "medium"}, "cache_control": {"type": "ephemeral"}},
          "price_usd_per_million_tokens": {"input": 4.0, "cached_input": 0.20, "output": 20.0}}
```

`options` are passed straight to the provider's API call. These prices are examples last seen in Oct–Nov 2026. Always check the provider's current price page before a live run.
