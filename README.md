# Beer Game Agents

LLM agents play the four-role **Beer Game** supply-chain simulation through the OpenAI or Anthropic API. Each experiment compares conditions, for example fictional student time pressure, and measures costs, bullwhip and pipeline underweighting.

This is a fresh, simplified successor to [gracemzzz/beer-game-experiment](https://github.com/gracemzzz/beer-game-experiment). The game engine and analysis reproduce that repo's Experiment 14 and 16 numbers exactly; the tests check this.

**AI agents working here:** read [AGENTS.md](AGENTS.md) and [HANDOFF.md](HANDOFF.md) first.

## Persona replications (Claude Code, no API)

[03: Master's students](experiments/03_masters_2x2/README.md) and [04: Supply-chain professionals](experiments/04_professionals_2x2/README.md) repeated the original undergraduate design. Both are complete; see the [three-cohort results and audit](experiments/PERSONA_COMPARISON.md). Each experiment README contains its setup, launch, status, audit and analysis instructions.

## Quick start (no API key, no cost)

Requires Python 3.10+ (3.9 works for everything except the Anthropic SDK). On the owner's Mac the conda environment `beergame` (Python 3.11) already exists; `conda activate beergame` uses it.

```bash
conda create -n beergame python=3.11 -y && conda activate beergame   # or: python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m pytest -q                                          # 54 tests, ~10 s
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

## Experiments

| Folder | What it runs | Status |
|---|---|---|
| [experiments/01_time_pressure_pilot](experiments/01_time_pressure_pilot/README.md) | One conversation plays all four roles; 120 s vs 8 s, education reading; 6 chains | Mock only |
| [experiments/02_participants_2x2](experiments/02_participants_2x2/README.md) | Simulated undergraduates played by Claude Code subagents (no API); 2 × 2 decision time × education video; no information sharing; 48 weeks; 52 teams, 208 participants; H1–H7 tests | Complete (results in its README) |

Experiment 02 is played by fresh Claude Code agents through a command-line game controller, so it makes no API calls. The run procedure is in its README.

```bash
python simulate.py experiments/02_participants_2x2 status      # progress of the subagent run
python analyze.py experiments/02_participants_2x2               # H1-H7 tables in results/
python figures.py experiments/02_participants_2x2               # 20 presentation charts in results/figures/ (needs matplotlib)
python persona_figures.py                                         # persona bar charts (02, 05, 03, 06, 04) in experiments/persona_figures/
python run.py experiments/02_participants_2x2 --workers 8      # free mock check (synthetic)
```

## Human study sample size

The planned human experiment (hypotheses in [human_study/HYPOTHESES.md](human_study/HYPOTHESES.md)) needs 272 completed participants under its provisional planning inputs (effect δ = 0.10 on the supply-line weight, awaiting the owner's confirmation; δ = 0.05 would need 992); see [human_study/SAMPLE_SIZE.md](human_study/SAMPLE_SIZE.md). Recompute all tables offline with:

```bash
python human_study/power.py
```

## How it works

```text
config.json ──► chain list (blocks × conditions)
                    │
for each week:  engine.observe(demand) ──► prompts.week_message ──► agent.reply ──► prompts.parse_orders ──► engine.commit(orders)
                    │                                                    │
                    └── every turn saved to runs/<chain>/turns.jsonl ◄───┘   cost ──► runs/spend_ledger.jsonl
after week N:   quiz (optional) ──► chain.json status = complete
analyze.py:     runs/ ──► results/ (weekly.csv, role_fits.csv, chains.csv, bullwhip_links.csv, conditions.csv, comparisons.csv, SUMMARY.md)
```

- A **chain** is one team of four roles (retailer, wholesaler, distributor, factory) playing N weeks. In `chain_agent` mode (experiment 01) one model conversation plays all four roles. In `participant_agents` mode (experiment 02) each role is a separate conversation: one simulated participant with a persona, who sees only their own screen.
- A **block** is one seed. The seed fixes the customer demand path and the student profiles. All conditions in a block share them, so they are matched.
- The model chooses every order. An invalid reply stops the chain (`failed`); orders are never filled in. API errors and the budget cap pause it (`stopped`); rerun to resume.

## Repository map

| Path | What it is |
|---|---|
| `run.py`, `analyze.py` | Run chains through the API (or the mock agent); build result tables |
| `simulate.py` | Game controller for Claude Code subagents (experiment 02) |
| `figures.py`, `beergame/figures.py` | Presentation charts (PNG) for a 2 × 2 experiment, drawn from `results/` |
| `persona_figures.py`, `beergame/persona_figures.py` | Bar charts comparing the undergraduate, business undergraduate, master's, business master's and professional cohorts by condition and measure |
| `beergame/engine.py` | Game physics: shipments, backlog, costs |
| `beergame/config.py` | Reads `config.json`, lists chains |
| `beergame/prompts.py` | What the model sees each week; reply parsing |
| `beergame/agents.py` | Mock, OpenAI and Anthropic backends |
| `beergame/budget.py` | Spending ledger and hard cap |
| `beergame/runner.py` | Plays chains, saves every turn, resumes |
| `beergame/participants.py` | Participant mode: personas, one conversation per role, participant screens |
| `beergame/analysis.py` | Outcomes, Croson & Donohue regressions (supply-line and inventory weights), matched comparisons |
| `beergame/factorial.py` | 2 × 2 hypothesis tests H1–H7 (effect coding, block fixed effects, clustered SEs, Holm) |
| `beergame/subagents.py` | Subagent runner: agent plan, briefs, controller, transcript audit |
| `prompts/` | Instruction, time-allowance, reading and video-transcript texts, plus the quizzes ([guide](prompts/README.md)) |
| `experiments/NN_name/` | One folder per experiment: `config.json`, `README.md`, `runs/`, `results/` ([guide](experiments/README.md)) |
| `human_study/` | Planned human study: hypotheses H1–H7 and sample size ([guide](human_study/README.md)) |
| `literature/` | Annotated reading list on making LLM agents behave like human participants ([list](literature/README.md)) |
| `tests/` | `python -m pytest -q` |

## The game

| Rule | Value |
|---|---|
| Roles | retailer → wholesaler → distributor → factory |
| Start | 12 cases in stock per role, 4 cases in every pipeline slot |
| Delays | order reaches the supplier next week; shipping 2 weeks; factory production 3 weeks |
| Costs | 0.5 per case in stock per week; 1.0 per unfilled (backlogged) case per week |
| Information | experiment 01: each role's state, everyone's inventory and recent orders. Experiment 02: each participant sees only their own screen |
| Customer demand | set per experiment, for example uniform 0–8 per week |

## Outcomes

Per chain: total, holding and backlog cost; order variance; bullwhip ratio (upstream ÷ adjacent downstream order variance, averaged over the three links, as in Croson & Donohue 2006); share of zero orders. **Pipeline underweighting** is measured as in Croson & Donohue (2006): each participant's Eq. 6 regression, fitted by OLS (Tobit as a check), gives a supply-line weight α_N and an inventory weight α_I, and the participant underweights the supply line when α_N > α_I. Conditions are compared on each weight, and a sign test counts underweighters per condition. Matched-pair comparisons use paired differences, t confidence intervals and an exact sign-flip test. Exact definitions are at the top of [beergame/analysis.py](beergame/analysis.py).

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
