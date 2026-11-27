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

## Starting a new experiment

1. Copy an existing folder without its `runs*/` and `results*/` folders: `mkdir experiments/02_name && cp experiments/01_time_pressure_pilot/{config.json,README.md} experiments/02_name/`
2. Edit `config.json` and `README.md`. Use new seeds, so samples stay separate.
3. Test with the mock agent, then run live.
4. Add a row to the index above and an entry to HANDOFF.md.

### config.json fields

| Field | Meaning |
|---|---|
| `weeks` | Weekly decisions per chain (the model is never told how many) |
| `demand` | `{"type": "uniform", "low": 0, "high": 8}` or `{"type": "step", "before": 4, "after": 8, "change_week": 5}` |
| `blocks` | `count` blocks with seeds `first_seed`, `first_seed + 1`, ... Each seed fixes demand and student profiles |
| `conditions` | Name → `label`, `fictional_seconds` (int or null), `reading` (file path or null) |
| `prompts` | `instructions`, `time_allowance`, `quiz` (null to skip the quiz) |
| `memory` | `full_conversation` (model sees all earlier weeks) or `current_week_only` (sees the current week + last 4 weeks of orders) |
| `agent` | `provider` (openai/anthropic), `model`, `max_output_tokens`, `options` (passed to the API), `price_usd_per_million_tokens` (`input`, `cached_input`, `output`, optional `cache_write`) |
| `budget_usd` | Hard cap on total spending for this experiment, all attempts included |
| `analysis` | `fit_weeks` (G regression uses weeks 1..fit_weeks; 22 as in Croson & Donohue) and `comparisons` (`[["B", "A"]]` means B minus A) |
