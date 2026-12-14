# 02: simulated undergraduate participants, 2 × 2 (H1–H7)

**Status:** complete (2026-11-28). 52 of 52 teams, 208 participants, 48 weeks plus the quiz. The audit found 0 violations across 32 agents. Results are below and in `results/`. The participants are played by fresh **Claude Code subagents** (the session's model, Claude Opus 5.5), launched from a Claude Code session. This makes **no API calls and costs no API money**; it uses the Claude Code plan's usage. The code also supports an API run (`run.py --live`), but this experiment refuses it.

## Question

How do simulated undergraduate participants behave in the planned human study? The design and hypotheses are those of [human_study/HYPOTHESES.md](../../human_study/HYPOTHESES.md):
- RQ1: decision time (H1–H3)
- RQ2: education (H4–H6)
- moderation (H7)

The results are AI role-play, not human data.

## Design

| Condition | Decision time | Videos watched before the game | Teams | Participants |
|---|---|---|---:|---:|
| AC | 120 s (adequate) | introduction + control (beer labels) | 13 | 52 |
| AE | 120 s (adequate) | introduction + education | 13 | 52 |
| TC | 8 s (tight) | introduction + control (beer labels) | 13 | 52 |
| TE | 8 s (tight) | introduction + education | 13 | 52 |

- **Teams and participants:** a team (chain) has four participants, one per role: retailer, wholesaler, distributor and brewery. 52 teams, **208 participants**.
  - The owner asked for 50 per group. 50 is not a multiple of 4, so there are 13 teams per group (52 people). `blocks.count` = 12 would give 48.
- **Blocks:** one seed fixes one customer-demand path (uniform 0–8 cases a week) and four personas in fixed roles. Each block has one team in each condition, so the conditions are matched. Seeds are 1470001–1470013.
- **Game:** 48 weeks. Participants are not told the length. Holding costs 0.5 and backorders 1.0 per case per week; costs are shown on screen but the rates are not stated, because the introduction doesn't state them.
- **No information sharing:** a participant sees only their own screen. The screen shows exactly the fields the owner's introduction lists:
  - customer orders
  - incoming delivery
  - outgoing delivery
  - inventory
  - backorders
  - this week's cost and total cost so far

  There is no supply line and no other roles' inventory, backorders, orders or costs.
- **Videos:** transcripts, verbatim from the owner's scripts:
  - Introduction, for everyone: [prompts/video_intro.md](../../prompts/video_intro.md).
  - Education: [prompts/video_education.md](../../prompts/video_education.md), the lesson part of `Beergame_Education.docx`. Its first five paragraphs are the introduction, so it isn't repeated. Two missing spaces were added.
  - Control: [prompts/video_control.md](../../prompts/video_control.md), the matched beer-label script, watched by the control groups in the education video's place.
- **Decision time:** fiction told to the participants (8 s or 120 s per weekly order). Real thinking time is not limited.
- **After the game:** three untimed manipulation-check questions ([prompts/quiz_participant.json](../../prompts/quiz_participant.json)) plus recall of the seconds per decision.

## Who plays the participants

- **Agents:** a Claude Code subagent (general-purpose type, the session's model) plays **one role** for **several teams of one condition**, for example the wholesaler of teams 1–7 in TE.
  - It never sees two roles of the same team, which would amount to information sharing.
  - It never sees another condition's videos or time limit.
- **Squads:** the four agents that share a set of teams form a squad, and must run at the same time.
  - There are 2 squads per condition (teams 1–7 and 8–13), so 8 squads and **32 agents**.
  - Each agent plays 7 or 6 participants.
- **What each agent receives:**
  - The task prompt [prompts/subagent_task.md](../../prompts/subagent_task.md), with the agent id, repo and experiment filled in. It says to use only the controller commands, to read no files, and to decide every order itself without code.
  - Then the controller prints its briefing, [prompts/subagent_brief.md](../../prompts/subagent_brief.md) filled in: the videos, its students' personas, the role and the time limit. The exact text is saved in `runs/_agents/<agent>/brief.md`.
- **The controller:** `simulate.py` (logic in `beergame/subagents.py`) is the game engine.
  - Each week it shows the agent its students' screens and accepts one order per student.
  - A team advances when all four roles have ordered.
  - Malformed input is refused and not recorded; an accepted order is final.
  - Every command an agent runs, with its printed output, is logged in `runs/_agents/<agent>/log.jsonl`.
- **Memory:** an agent's own conversation holds its students' earlier screens and orders.

### Limitations to report with any result

- **Shared mind:** the students played by one agent are not independent people. One mind decides for 6–7 students, and it can carry what it learned with one student over to another, even though it is told not to.
- **Agents are nested in conditions:** each condition has 8 agents, 2 per role. An idiosyncrasy of one agent is therefore partly confounded with its condition. The hypothesis tests treat participants as clustered by team, not by agent, so their standard errors are optimistic. `participants.csv` records the agent for each participant.
- **Rule compliance is prompt-based:** agents are told not to read project files. Check this afterwards in the subagent transcripts (see the run procedure below).

## Run procedure (from a Claude Code session in this repo)

1. `python simulate.py experiments/02_participants_2x2 setup`. This writes `runs/agents.json`, the briefs and the team folders, and is safe to rerun.
2. `python simulate.py experiments/02_participants_2x2 agents` lists the 8 squads and their 4 agent ids.
3. **Launch squads in waves.** For each squad, launch its 4 agents in one message: Agent tool, `subagent_type: general-purpose`, `run_in_background: true`, prompt = `prompts/subagent_task.md` with `{AGENT}`, `{REPO}` (absolute repo path) and `{EXPERIMENT}` (`experiments/02_participants_2x2`) filled in. The four agents of a squad must run at the same time.
4. Track progress with `python simulate.py experiments/02_participants_2x2 status`.
5. **If an agent stops early:** launch a fresh agent with the same id and prompt. The controller resumes from the recorded orders. Report every relaunch.
6. **Audit:** check the subagent transcripts in `~/.claude/projects/<this project>/<session>/subagents/` for any file read or edit. Record the result in HANDOFF.md.
7. `python analyze.py experiments/02_participants_2x2` writes `results/`:
   - `SUMMARY.md` (H1–H7 table)
   - `hypothesis_tests.csv`
   - `cell_means.csv`
   - `participants.csv`
   - `simple_effects.csv` (each factor's effect within each group; additional analysis, not a planned test)
   - `chains.csv`, `role_fits.csv`, `weekly.csv`, `bullwhip_links.csv` (Croson & Donohue's amplification ratios and sign test per group)
8. `python figures.py experiments/02_participants_2x2` draws 20 presentation charts into `results/figures/` (needs matplotlib).

Once the real run has started, do not change this folder's prompts or config. Create `03_...` instead.

## Results (AI role-play, not human data)

Run on 2026-11-28 with 32 Claude Code subagents (Opus 5.5).
- **Run log:** 9,984 weekly orders and 208 quiz answers recorded. No rejected inputs, no waits, no relaunches.
- **Agent usage:** 52 tool calls and 68–90k tokens per agent, 5–7 minutes each, about 40 minutes in total.
- **Audit:** 32 of 32 transcripts checked. Every tool call was the agent's own `simulate.py` command.

**Manipulation checks:**
- Quiz score out of 3: control 1.96 (120 s) and 1.85 (8 s); education 2.96 (both decision times).
- Recall of the seconds per decision: 100% correct.

**Cell means:**

| | 120 s + control | 120 s + education | 8 s + control | 8 s + education |
|---|---:|---:|---:|---:|
| Supply-line weight α_N, participant mean | −0.126 | −0.148 | −0.065 | −0.136 |
| Inventory weight α_I, participant mean | −0.257 | −0.268 | −0.223 | −0.255 |
| Participants underweighting (α_N > α_I) | 52 of 52 | 52 of 52 | 51 of 52 | 52 of 52 |
| Total cost per team | 1,084.8 | 1,062.0 | 1,167.7 | 1,031.6 |
| Order variance | 4.41 | 3.26 | 5.78 | 3.44 |
| Bullwhip ratio (upstream ÷ adjacent downstream order variance, mean of 3 links) | 1.33 | 1.21 | 1.38 | 1.12 |
| Order variance ÷ customer demand variance, mean of 4 roles (descriptive) | 0.65 | 0.49 | 0.86 | 0.51 |

**Bullwhip ratio.** It follows Croson & Donohue (2006, section 3.2): for each team, the order variance of each upstream role divided by that of the adjacent downstream role (wholesaler/retailer, distributor/wholesaler, factory/distributor), averaged over the three links. This definition was chosen after the first results had been seen. Before that, H3b and H6b used order variance ÷ customer demand variance, which stays in the tables as `bullwhip_vs_demand` and is not tested.

Their description of amplification, per group (`results/bullwhip_links.csv`): the ratio of the roles' average order variances, and the number of links where variance increased from the downstream to the upstream role (exact two-sided binomial sign test against 50%).

| | 120 s + control | 120 s + education | 8 s + control | 8 s + education |
|---|---:|---:|---:|---:|
| Wholesaler / retailer | 1.35 | 1.01 | 1.32 | 0.92 |
| Distributor / wholesaler | 1.38 | 1.40 | 1.41 | 1.21 |
| Factory / distributor | 1.29 | 1.23 | 1.44 | 1.29 |
| Links with an increase | 35 of 39 (p < .001) | 31 of 39 (p < .001) | 37 of 39 (p < .001) | 27 of 39 (p = .024) |

**Pipeline underweighting (Croson & Donohue 2006):** 207 of 208 simulated participants put less weight on their supply line than on their stock (α_N > α_I); two-sided sign test p < .001. Both weights are negative: a higher α_N means a weaker reaction to cases on order.

**Hypothesis tests.** Effects are effect-coded:
- β_T = 8 s minus 120 s, averaged over videos
- β_E = education minus control, averaged over decision times
- β_TE = education effect at 8 s minus education effect at 120 s

The "Agent-clustered p" column applies to the participant-level weights only. The "Squad A / squad B" columns give the estimate within each independent agent set.

| | Outcome | Effect | Estimate | p (Holm) | Agent-clustered p | Squad A / squad B |
|---|---|---|---:|---:|---:|---|
| H1 | supply-line weight α_N | β_T | +0.036 | .015 | .12 | +0.074 / −0.007 |
| H4 | supply-line weight α_N | β_E | −0.047 | .004 | .048 | −0.060 / −0.031 |
| H2 | total cost | β_T | +26.3 | .13 | | +52.6 / −4.4 |
| H3a | order variance | β_T | +0.78 | .022 | | +1.12 / +0.38 |
| H3b | bullwhip | β_T | −0.023 | .49 | | +0.109 / −0.178 |
| H5 | total cost | β_E | −79.4 | <.001 | | −68.8 / −91.9 |
| H6a | order variance | β_E | −1.74 | <.001 | | −1.87 / −1.60 |
| H6b | bullwhip | β_E | −0.186 | <.001 | | −0.200 / −0.171 |
| H7 | supply-line weight α_N | β_TE | −0.049 | .10 | .30 | −0.127 / +0.043 |
| H7 | total cost | β_TE | −113.3 | <.001 | | −103.0 / −125.4 |
| H1 | inventory weight α_I | β_T | +0.024 | .16 | .34 | +0.039 / +0.006 |
| H4 | inventory weight α_I | β_E | −0.021 | .16 | .39 | −0.039 / −0.001 |
| H7 | inventory weight α_I | β_TE | −0.020 | .40 | .68 | −0.109 / +0.083 |

**What holds up:**
- **Education (RQ2) is robust.** The education video lowered total cost, order variance and bullwhip in every analysis and in both independent agent sets.
- **Education strengthened the reaction to the supply line (H4).** α_N fell by 0.047 (education minus control). It stays significant with agent-clustered standard errors (p = .048) and has the same sign in both squads.
  - The inventory weight did not change significantly (−0.021, Holm p = .16), so the change is specific to the supply line.
  - The Tobit fit gives a smaller effect (−0.026, p = .099).
- **Moderation (H7) on cost.** The cost reduction from education was larger at 8 s (8 s + education minus 8 s + control = −136) than at 120 s (120 s + education minus 120 s + control = −23). This holds in both squads.

**What does not hold up:**
- **H7 on underweighting is null.** The education effect on α_N was −0.071 at 8 s and −0.023 at 120 s, but the difference (−0.049) is not significant (p = .10), and the two squads have opposite signs.
- **Decision time (RQ1) is not robust.**
  - H1 on α_N is significant pooled (p = .015), but it has opposite signs in the two agent sets and is not significant with agent-clustered standard errors (p = .12).
  - H3a favours the hypothesis, with the same sign in both squads.
  - H3b is null: 8 s minus 120 s = −0.023 (Holm p = .49), opposite to the predicted direction, with opposite signs in the two squads. Tight time raised order variance at every role by a similar proportion, so the ratios between adjacent roles did not change.
  - H2 is not significant pooled (Holm p = .13).
- **The time effect appears only without education:**
  - 8 s + control minus 120 s + control: α_N +0.061, cost +83.
  - 8 s + education minus 120 s + education: α_N +0.012, cost −30.
- The pooled p-values are optimistic because of the agent-dependence limitation above. Treat the squad split and agent-clustered rows as the honest check.

**Additional analysis: effects within each group** (`results/simple_effects.csv`; figures 8 and 9). These are not planned tests: they were added after the results were seen, and p is not adjusted.

| Comparison | α_N | Total cost | Order variance | Bullwhip |
|---|---:|---:|---:|---:|
| 8 s + control minus 120 s + control | +0.061 (p = .005; squads +0.137 / −0.029) | +83 (p < .001) | +1.37 (p < .001) | +0.05 (p = .43) |
| 8 s + education minus 120 s + education | +0.012 (p = .35) | −30 (p = .08) | +0.18 (p = .62) | −0.09 (p = .11) |
| 120 s + education minus 120 s + control | −0.023 (p = .27) | −23 (p = .23) | −1.15 (p = .03) | −0.12 (p = .002) |
| 8 s + education minus 8 s + control | −0.071 (p < .001; agent-clustered .07) | −136 (p < .001) | −2.34 (p < .001) | −0.26 (p < .001) |

- Among control-video teams, the 8 s deadline raised cost and order variance, with the same sign in both squads. It did not change the bullwhip ratio (+0.05, p = .43; squads +0.16 / −0.09).
- Its effect on α_N is not robust: the squads have opposite signs, and the agent-clustered p is .11.
- Among education-video teams, the deadline changed nothing significantly.

## Analysis

The model is in `beergame/factorial.py`, following HYPOTHESES.md:
- **Coding:** effect-coded T (8 s = tight) and E (education), with block fixed effects.
- **Effects:**
  - β_T = 8 s minus 120 s
  - β_E = education minus control video
  - β_TE = education effect at 8 s minus education effect at 120 s
- **Pipeline underweighting (H1, H4, H7)** is measured as in Croson & Donohue (2006). Each participant's Eq. 6 regression, fitted by OLS over weeks 1–46 (dropping the final two weeks, as they did), gives an inventory weight α_I and a supply-line weight α_N.
  - A participant underweights the supply line when α_N > α_I. A sign test counts underweighters.
  - Conditions are compared on each weight separately, as in their footnote 7: α_N is the hypothesis's own test, α_I a companion test with no predicted direction.
  - Model: one row per participant, standard errors clustered by team, t on teams − 1 degrees of freedom.
  - Sensitivity rows use Tobit weights and team means.
  - This measure was adopted on 2026-11-29, after the results had been seen, to follow the literature rather than a one-number summary used before. The change and the earlier numbers are recorded in HANDOFF.md.
- **H2, H3a, H3b, H5, H6a, H6b and H7 on cost:** one row per team, OLS.
- **Holm correction** within each family:
  - primary: H1, H4 (α_N)
  - secondary: H2, H3a, H3b, H5, H6a, H6b
  - moderation: H7 on α_N and on cost
  - inventory weight: H1, H4, H7 on α_I

## Free mock check

```bash
python run.py experiments/02_participants_2x2 --workers 8      # rule-based mock agent (synthetic, free)
python analyze.py experiments/02_participants_2x2 --mock
```
