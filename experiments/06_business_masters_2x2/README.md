# 06: Business-school master's students in the Beer Game

**Status (2026-12-17): complete.** All 52 teams, 9,984 weekly orders and 208 quizzes; every team replays exactly through the engine. Tool audit: 32 agents, 0 violations, all transcripts on claude-opus-5-5. No relaunches, no rejected inputs. Played by Claude Code subagents (Claude Opus 5.5), no API calls. AI role-play, not human data.

Repeat [Experiment 03](../03_masters_2x2/README.md) in all four time × video cells, with its 13 block seeds (1470001–1470013), role assignments, 48 weeks, two squads per cell and 46-week primary OLS fit. The only change: every participant's major is **business administration** (`subagents.major` in config.json) instead of a major drawn from 16 at random. All other seeded traits (numeracy, organization, uncertainty, risk, games, motive) are unchanged. Same brief as 03 (`prompts/persona_brief.md`), so the only prompt change is the major.

Report cell means and the original H1–H7 contrasts. The subtraction is **business-school master's students minus original (mixed-major) master's students (03)**. This is sensitivity to the prompted major against a historical run, not a human education effect.

## Run from the repository root

Use a Claude Code session on `claude-opus-5-5` (Claude plan, not the API). Initialize once; use status thereafter. A full independent rerun needs a fresh numbered folder with this config, not a reset of existing runs.

```bash
python simulate.py experiments/06_business_masters_2x2 setup
python simulate.py experiments/06_business_masters_2x2 agents
python simulate.py experiments/06_business_masters_2x2 status
```

For each listed squad, launch four fresh general-purpose Agent tool workers **together**, one per printed role ID, each given exactly [this task](../../prompts/persona_task.md) with {REPO}, {EXPERIMENT} (`experiments/06_business_masters_2x2`) and {AGENT} filled in. Do not substitute scripted orders or another model. Keep interrupted attempts and resume the existing workers; never restart chains.

After all 52 teams finish, use the coordinator session's subagent transcript directory as TRANSCRIPTS_DIR:

```bash
python simulate.py experiments/06_business_masters_2x2 audit TRANSCRIPTS_DIR
python analyze.py experiments/06_business_masters_2x2
python persona_figures.py
```

## Results (AI role-play, not human data)

Matched differences, business-school master's students minus original master's students (06 − 03), averaged over all four cells. Pairs share block, condition and role. Paired t-tests treat pairs as independent although one agent played 6–7 participants, so p-values are too small.

| Measure | Difference | n | paired p |
|---|---:|---|---:|
| Total cost per team | −35.9 | 52 team pairs | < .001 |
| Order variance | −0.11 | 52 team pairs | .48 |
| Bullwhip ratio | −0.075 | 52 team pairs | .001 |
| Supply-line weight α_N | −0.012 | 208 participant pairs | .23 |
| Inventory weight α_I | +0.003 | 208 participant pairs | .77 |

Cell-mean cost differences: AC −48, AE −57, TC −39, TE +0.5 (06 minus 03), so the lower cost comes from three of the four cells. Underweighting (α_N > α_I): 207/208 participants (99.5%). Full H1–H7 tests: [results/SUMMARY.md](results/SUMMARY.md). Charts with all five cohorts: [persona_figures](../persona_figures/0_all_metrics.png). The baseline ran on an earlier date, so this is not a contemporaneous control.
