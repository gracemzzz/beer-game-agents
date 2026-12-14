# 01 — Time-pressure pilot (API)

**Status:** set up, not yet run live. Model and prices still need the project owner's confirmation.

## Question

Does a model portraying ordinary student players order differently when the fictional students are told they have **8 seconds** instead of **120 seconds** per decision, and does a short **causal education reading** change that? This is the old repo's Experiment 14 design, now played through the provider API instead of local agent sessions.

## Design

| Condition | Fictional time per decision | Reading |
|---|---:|---|
| A | 120 s | control (document design, 170 words) |
| B | 8 s | control |
| C | 8 s | education (supply-chain delays, 170 words) |

- One **chain** = one model conversation that plays all four roles for 24 weeks, then answers a 4-question quiz.
- One **block** = one seed = one demand path (uniform 0–8 cases/week) and one assignment of student profiles. A, B and C in the same block see the identical demand path, so they are matched.
- Pilot size: 2 blocks × 3 conditions = 6 chains. Seeds 1460001–1460002 (new seeds; the old Experiment 14 used 1450001–1450010).
- The seconds are fiction. The model's real response time is never limited.

## Comparisons (set in config.json)

- **B − A**: effect of fictional time pressure (same reading).
- **C − B**: effect of the education reading (same time pressure).

Outcomes: total/holding/backlog cost, order variance, bullwhip, zero-order share, and pipeline underweighting as in Croson & Donohue (2006): supply-line weight α_N, inventory weight α_I and the share of roles with α_N > α_I (OLS; Tobit as a check). See `beergame/analysis.py` for exact definitions.

## Link to the study hypotheses

The study hypotheses are in [human_study/HYPOTHESES.md](../../human_study/HYPOTHESES.md). This pilot gives AI role-play analogues of some of them:

- **B − A** (8 s minus 120 s, control reading) corresponds to H1–H3: tight deadlines increase the supply-line weight α_N (weaker reaction to cases on order), total cost, order variance and bullwhip.
- **C − B** (education minus control reading, both 8 s) corresponds to H4–H6, but only under the tight deadline.
- **H7** (does decision time moderate the education effect?) needs a fourth condition, 120 s + education reading. This pilot does not have it.

## Before running live

1. Confirm `agent.provider`, `agent.model` and `agent.options` in `config.json`.
2. Fill in `agent.price_usd_per_million_tokens` from the provider's current price page (live runs refuse to start without it).
3. Confirm `budget_usd` (hard cap for this experiment, all attempts included).
4. Run one chain first and check its cost: `python run.py experiments/01_time_pressure_pilot --live --chains b01_A`

## Commands

```bash
python run.py experiments/01_time_pressure_pilot            # mock test run (free)
python analyze.py experiments/01_time_pressure_pilot --mock
python run.py experiments/01_time_pressure_pilot --live     # real run
python analyze.py experiments/01_time_pressure_pilot
```
