# 04: Supply-chain professionals in the Beer Game

**Status (2026-12-13): complete.** All 52 teams, 9,984 weekly orders and 208 quizzes. The tool audit covered all 32 agents with zero prohibited calls. Two week-2 distributor orders did not have a matching screen in the participant transcript; the comparison includes a sensitivity check for those blocks. AI role-play, not human data. See the [three-cohort comparison](../PERSONA_COMPARISON.md) for estimates, execution exceptions and limitations, and the [results](results/SUMMARY.md) for all tests.

Repeat [Experiment 02](../02_participants_2x2/README.md) in all four time x video cells, using its 13 block seeds, role assignments, 48 weeks, two squads per cell and 46-week primary OLS fit. All four participants in each team have the new background. Original seeded fields and behavioral traits are reused; undergraduate year is not used for the new backgrounds. Nobody has played the Beer Game. Master's students have no supply-chain work experience; professionals have experience coordinating orders and deliveries. The common briefing uses neutral participant wording instead of the original ordinary-student/nonexpert instruction. No new undergraduate cohort.

Report the cell means and original H1-H7 contrasts for this cohort and the matched original undergraduate run. The subtraction is **supply-chain professionals minus original undergraduates**. Preserve the original contrast definitions and null/opposite findings. This is sensitivity to the whole prompted persona against a historical run, not a human education or experience effect.

## Run from the repository root

Use a Claude Code session pinned to the original model, `claude-opus-5-5`, on the Claude plan, not the API. Initialize once; use status thereafter. A full independent rerun needs a fresh numbered folder with this config, not a reset of existing runs.

```bash
python simulate.py experiments/04_professionals_2x2 setup
python simulate.py experiments/04_professionals_2x2 agents
python simulate.py experiments/04_professionals_2x2 status
```

In that Claude Code session, for each listed squad launch four fresh general-purpose Agent tool workers **together**, one per printed role ID. Give each exactly [this task](../../prompts/persona_task.md) with {REPO}, {EXPERIMENT} (`experiments/04_professionals_2x2`) and {AGENT} filled in. Workers inherit the pinned model. Do not substitute scripted orders or another model. Keep one coordinator session per experiment so its participant transcripts can be audited together. Retain interrupted attempts and resume the existing workers when possible, never restart the chains.

After all 52 teams finish, use the actual coordinator transcript directory in place of TRANSCRIPTS_DIR:

```bash
python simulate.py experiments/04_professionals_2x2 audit TRANSCRIPTS_DIR
python analyze.py experiments/04_professionals_2x2
```
