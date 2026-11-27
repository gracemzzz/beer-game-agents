# HANDOFF — read this first, update it last

This file is how one agent session hands work to the next. **Before ending a session, update "Current state" and "Next steps", then add a dated entry at the top of the "Progress log".** Keep entries short and factual: what changed, what was verified, what is unfinished.

## Current state (2026-11-27)

- The repo is built, tested (21 tests pass) and pushed to GitHub: https://github.com/gracemzzz/beer-game-agents
- The full pipeline works offline with the mock agent: run → resume → analyze.
- The engine and analysis exactly reproduce the old repo (`tests/test_engine.py`, `tests/test_analysis.py`):
  - Experiment 14 chain c3m001-A states, demand path and profiles
  - costs 592/577/15, order variance 16.7088, bullwhip 2.3203
  - Experiment 16 OLS and Tobit G for every role
- The OpenAI and Anthropic backends are tested only with fake clients. **No live API call has been made from this repo yet.** The first live chain is the real end-to-end test.
- Experiment `01_time_pressure_pilot` is configured: A/B/C × 2 blocks = 6 chains, 24 weeks, quiz. It is **not runnable live yet** because model prices are blank on purpose (see Open questions).
- Verified with Python 3.9.13 (anaconda at `~/opt/anaconda3/bin/python3`): numpy 1.23, pandas 1.4, scipy 1.9, openai 2.48. The `anthropic` SDK is not installed there, and anthropic 1.x needs Python ≥ 3.10.

## Next steps (in order)

1. **Owner decides** the model, prices and budget for pilot 01 (see Open questions). Fill in `experiments/01_time_pressure_pilot/config.json`.
2. Run one live chain (`--live --chains b01_A`). Check `runs/b01_A/turns.jsonl` (replies valid? reasoning tokens? stop reasons?) and `runs/spend_ledger.jsonl` (cost per chain). Fix any backend issue the real API reveals. The Anthropic `cache_control` / `output_config` options are untested against the live API.
3. If the cost is acceptable, run the remaining pilot chains and `python analyze.py experiments/01_time_pressure_pilot`.
4. Possible additions, only when needed:
   - "one agent per role" mode (four separate conversations per chain, each seeing only its own role)
   - Sterman (1989) decision-rule fit (the old repo's Experiment 16 `reanalyse.py` has it)
   - the 32 hypothetical probe scenarios from old Experiment 14
   - power calculations (old Experiments 15/16)

## How to pick up

```bash
cd beer-game-agents
python -m pytest -q                                              # must pass
python run.py experiments/01_time_pressure_pilot --status        # mock progress
python run.py experiments/01_time_pressure_pilot --live --status # live progress and spend
cat experiments/01_time_pressure_pilot/README.md
```

## Key decisions and why

| Decision | Why |
|---|---|
| One model conversation plays all four roles of a chain | Same as old Experiment 14 (latest design). Limitation: the four "students" are not independent agents. |
| `memory: full_conversation` by default | Mirrors Experiment 14's persistent agent context: the model sees all earlier weeks and its own earlier answers (text only, not hidden reasoning). `current_week_only` is available and cheaper. |
| Structured JSON output with named role keys | Avoids order-position mistakes. Parsing is strict: wrong keys, negative or non-integer values fail the chain. |
| Invalid reply → chain `failed`, never auto-retried | Old repo rule: no fabricated, default or silently resampled decisions. `--restart-failed` keeps the failed attempt in `runs/_failed_attempts/`, and reports must mention restarts. |
| API error/budget → chain `stopped`, rerun resumes | No reply was received, so asking again is not a resample. Resume replays saved orders through a fresh engine and checks every state. |
| Unknown-usage failures are charged at worst case in the ledger | Conservative: a timed-out request may still be billed. |
| Prices live in each config; live runs refuse without them | Prices change; the run records what was assumed. |
| New seeds 1460001+ for pilot 01 | Keeps the new sample separate from old Experiment 14 (1450001–1450010). Reusing those seeds would reproduce Experiment 14's demand paths exactly, if a direct comparison is ever wanted. |
| OLS G is primary, Tobit G is sensitivity | Follows the old repo's latest handoff: "OLS is a transparent baseline; zero-censored normal regression is sensitivity." Old Experiment 16 found the time-pressure effect on G depends on the estimator. Do not pick whichever is significant. |
| Mock data never committed | It is synthetic; `runs_mock/` and `results_mock/` are gitignored. |

## What carried over from the old repo, and what did not

Old repo (closed 2026-11-27, read-only by convention): https://github.com/gracemzzz/beer-game-experiment. Local copy: `~/Desktop/Y3S1/Project/beer_game_experiment`. Its own handoff is `AGENT_HANDOFF.md` there. Do not add new work to it.

- **Carried over:** the engine (`src/beergame_study/manual_weekly_v3.py`), Experiment 14 design (A = 120 s + control, B = 8 s + control, C = 8 s + education), reading texts (unchanged), quiz (unchanged), student profiles, demand generator, outcome definitions, Croson–Donohue G with OLS + Tobit (Experiment 16), matched-block sign-flip inference, budget-cap discipline, keys only in env vars.
- **Changed:** prompts adapted for direct API use (see `prompts/README.md`). The old local-agent "controller/transport" CLI was replaced by direct API calls.
- **Not carried over:** 70 historical study modules, hash-chained event logs, probes, human-study design and power analysis (old Experiments 15/16), report/figure publishers, the shared old $5 API ledger. The old ledger is separate: it recorded about $1.18 of its $5 cap as of its last handoff.
- **Old results worth knowing:** Experiment 14 (one model, GPT-6 Astra/xhigh via local agent sessions, 10 blocks) found every planned contrast in the predicted direction, with Holm p = 0.0098. Under time pressure (B − A), the probe pipeline response fell by 0.123 and total cost rose by 68.5 per chain. Experiment 16's in-game G reanalysis found the B − A effect on G is +0.001 under OLS (p = 0.93) but positive under Tobit and Sterman fits. These are AI role-play results, not human evidence.

## Open questions for the project owner

1. **Which model(s) and reasoning effort** for pilot 01? The config currently says `gpt-6-astra` with `xhigh` effort, matching old Experiment 14, but no price is known for it. Old-repo reference prices (2026-10-20): gpt-6-luna $0.10/$0.01/$0.50, gpt-5.6-luna $0.20/$0.02/$1.20, gpt-5.6-sol $4/$0.40/$20, claude-haiku-5-5 $0.10/$0.01/$0.50 per million input/cached/output tokens. Anthropic (2026-11-03): claude-opus-5-5 $4/$20, claude-sonnet-5-5 $2/$10.
2. **Budget cap** for this repo. The config placeholder is $1.00 and has not been approved.
3. Should the next study use **one agent per role** instead of one agent per chain?

## Progress log (newest first)

### 2026-11-27 — Old repo closed (Claude Code, Opus 5.5)

- Old repo gracemzzz/beer-game-experiment: committed and pushed the previously unsaved Experiment 16 folder plus its README links (commit 255e457c). Added a "Closed 27 November 2026" note at the top of its README pointing here. It was not archived on GitHub (owner's choice); its local copy is clean and in sync.
- Opened this repo in its own VS Code window. No code changes.

### 2026-11-27 — Repo created (Claude Code, Opus 5.5)

- Read the old repo's AGENT_HANDOFF.md, AGENTS.md, Experiment 14 (protocol, prompts, controller) and Experiment 16 (reanalysis code and report).
- Built the new repo: `beergame/` package (engine, config, prompts, agents, budget, runner, analysis), `run.py`, `analyze.py`, prompts, experiment 01 config, 21 tests.
- Verified: engine replay of Experiment 14 chain c3m001-A has 0 mismatches. Analysis reproduces Experiment 14 chain values and Experiment 16 G estimates. The mock pilot (6 chains) runs, and its comparisons are exactly 0. Resume after a simulated API failure gives identical orders. The budget cap stops a run.
- Not done: no live API call; model, prices and budget await the owner.
- Created the GitHub repo gracemzzz/beer-game-agents (public, matching the old repo) and pushed.
