# Experiments

One folder per experiment, numbered in order. Each contains:

| Path | Contents |
|---|---|
| `config.json` | The full design: weeks, demand, blocks/seeds, conditions, prompts, model, prices, budget, comparisons |
| `README.md` | Question, design, status, and how to run |
| `runs/` | Live data, one folder per chain + `spend_ledger.jsonl`. **Never edit.** Committed to git |
| `results/` | Tables produced by `analyze.py`. Can be regenerated at any time |
| `runs_mock/`, `results_mock/` | Synthetic mock-agent output. Not committed |

## Index

| # | Experiment | Status |
|---|---|---|
| 01 | [Time-pressure pilot](01_time_pressure_pilot/README.md): A = 120 s + control, B = 8 s + control, C = 8 s + education; 2 blocks | Set up; awaiting model/price/budget decision |
| 02 | [Simulated participants, 2 × 2](02_participants_2x2/README.md): 120 s / 8 s × control / education video; played by Claude Code subagents (no API); no information sharing; 48 weeks; 52 teams = 208 participants; H1–H7 | Complete (2026-11-28) |
| 03 | [Master’s students](03_masters_2x2/README.md), matched four-cell repeat of 02 | Complete |
| 04 | [Supply-chain professionals](04_professionals_2x2/README.md), matched four-cell repeat of 02 | Complete |
| 05 | [Business-school undergraduates](05_business_undergrads_2x2/README.md): 02 with every major set to business administration | Complete (2026-12-17) |
| 06 | [Business-school master's students](06_business_masters_2x2/README.md): 03 with every major set to business administration | Complete (2026-12-17) |

[Results across all three personas](PERSONA_COMPARISON.md).

## Starting a new experiment

1. Copy an existing folder without its `runs*/` and `results*/` folders: `mkdir experiments/02_name && cp experiments/01_time_pressure_pilot/{config.json,README.md} experiments/02_name/`
2. Edit `config.json` and `README.md`. Use new seeds, so samples stay separate.
3. Test with the mock agent, then run live.
4. Add a row to the index above and an entry to HANDOFF.md.

### config.json fields

| Field | Meaning |
|---|---|
| `mode` | `chain_agent` (default: one conversation plays all four roles) or `participant_agents` (one conversation per role; see `beergame/participants.py`) |
| `runner` | Optional. `claude_code_subagents`: played by Claude Code agents via `simulate.py`, never the API. Needs `subagents`: `squads_per_condition`, `brief`, `model` |
| `weeks` | Weekly decisions per chain (the model is never told how many) |
| `demand` | `{"type": "uniform", "low": 0, "high": 8}` or `{"type": "step", "before": 4, "after": 8, "change_week": 5}` |
| `blocks` | `count` blocks with seeds `first_seed`, `first_seed + 1`, ... Each seed fixes demand and student profiles |
| `conditions` | Name → `label`, `fictional_seconds` (int or null), `reading` (file path or null; chain mode). Participant mode: `videos`, a list of `{"title", "file"}` transcripts shown in order. Optional `factors` `{"T": 0/1, "E": 0/1}` for the 2 × 2 analysis |
| `prompts` | `instructions`, `time_allowance`, `quiz` (null to skip the quiz) |
| `memory` | `full_conversation` (model sees all earlier weeks) or `current_week_only` (sees the current week + last 4 weeks of orders) |
| `agent` | `provider` (openai/anthropic), `model`, `max_output_tokens`, `options` (passed to the API), `price_usd_per_million_tokens` (`input`, `cached_input`, `output`, optional `cache_write`) |
| `budget_usd` | Hard cap on total spending for this experiment, all attempts included |
| `analysis` | `fit_weeks` (the Croson & Donohue Eq. 6 regression uses weeks 1..fit_weeks; 22 as in Croson & Donohue), `comparisons` (`[["B", "A"]]` means B minus A), and `factorial: true` for the H1–H7 tests (needs four conditions with `factors`) |
