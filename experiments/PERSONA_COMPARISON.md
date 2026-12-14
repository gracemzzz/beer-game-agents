# How sensitive were the Beer Game results to the AI persona?

**Pipeline underweighting persisted; the average response to the lesson did not reproduce at its original magnitude.** Of 208 simulated participants per cohort, 207 undergraduates, 206 master’s students and 205 supply-chain professionals weighted outstanding orders less than inventory. Yet the lesson shifted the mean supply-line coefficient by −0.0469 for undergraduates, +0.0004 for master’s students and −0.0066 for professionals (lesson minus control, averaged over decision times). Both new cohorts still showed lower costs and lower order variance with the lesson.

## What was compared

Each cohort used the same 13 demand seeds, four decision-time × video cells, 52 four-role teams, 48 weeks, first 46 weeks for the primary OLS fits, and the same Claude Code model. The new runs retained the seeded behavioral traits and fields of study. Both used a neutral participant brief instead of the original ordinary-student/nonexpert wording. The master’s profiles had no supply-chain work experience; the professional profiles had worked on orders and deliveries. No persona had played the Beer Game. The control video was about beer labels; “lesson” means the Beer Game education video, not the participant’s degree.

The tables compare the two new cohorts to the **historical** undergraduate run. A more negative supply-line coefficient (α_N) means a stronger reduction in orders in response to cases already on order, all else equal. Relative underweighting is the within-participant comparison α_N > α_I, not an α_N cutoff. Costs are per team in game units. The bullwhip measure is the mean of the three adjacent upstream/downstream order-variance ratios.

## Did the level of underweighting change?

| Measure | Undergraduate | Master’s | Professional | Master’s − undergraduate | Professional − undergraduate |
|---|---:|---:|---:|---:|---:|
| Supply-line weight (α_N) | −0.1187 | −0.1220 | −0.1188 | −0.0033 | −0.0001 |
| Inventory weight (α_I) | −0.2508 | −0.2533 | −0.2429 | −0.0025 | 0.0079 |
| Total cost per team | 1,086.53 | 1,087.23 | 1,111.68 | 0.70 | 25.15 |
| Order variance | 4.221 | 3.864 | 3.637 | −0.357 | −0.584 |
| Bullwhip ratio | 1.261 | 1.274 | 1.302 | 0.013 | 0.041 |
| Participants underweighting (out of 208) | 207 | 206 | 205 | −1 | −2 |

[Bar charts of every measure by persona and condition](persona_figures/0_all_metrics.png) (one chart per measure and the plotted numbers in [persona_figures/](persona_figures/); `python persona_figures.py`).

These are equally weighted means across all four conditions (the last row is a count). Similar overall means do not imply identical behavior in each condition. Here are the four supply-line means:

| Condition: mean α_N | Undergraduate | Master’s | Professional | Master’s − undergraduate | Professional − undergraduate |
|---|---:|---:|---:|---:|---:|
| 120 s + control video | −0.1256 | −0.1530 | −0.1274 | −0.0273 | −0.0017 |
| 120 s + education video | −0.1482 | −0.0978 | −0.1357 | 0.0504 | 0.0126 |
| 8 s + control video | −0.0649 | −0.0914 | −0.1036 | −0.0265 | −0.0388 |
| 8 s + education video | −0.1360 | −0.1456 | −0.1085 | −0.0096 | 0.0275 |

## Did the original treatment effects change?

**T** = 8 s minus 120 s, averaged over videos. **E** = lesson minus control, averaged over decision times. **TE** = (lesson minus control at 8 s) minus (lesson minus control at 120 s). The last two columns compare those effects across personas, calculated before rounding. They are not tests of whether two separate p-values differ.

| Measure | Undergraduate | Master’s | Professional | Master’s − undergraduate | Professional − undergraduate |
|---|---:|---:|---:|---:|---:|
| H1 · supply-line weight · T | 0.0365 | 0.0069 | 0.0254 | −0.0296 | −0.0111 |
| H2 · total cost · T | 26.29 | 25.54 | −3.52 | −0.75 | −29.81 |
| H3a · order variance · T | 0.777 | 0.637 | 0.730 | −0.140 | −0.047 |
| H3b · bullwhip · T | −0.023 | 0.018 | −0.031 | 0.041 | −0.007 |
| H4 · supply-line weight · E | −0.0469 | 0.0004 | −0.0066 | 0.0473 | 0.0403 |
| H5 · total cost · E | −79.44 | −87.54 | −39.83 | −8.10 | 39.62 |
| H6a · order variance · E | −1.743 | −1.534 | −1.755 | 0.209 | −0.012 |
| H6b · bullwhip · E | −0.186 | −0.119 | 0.063 | 0.067 | 0.249 |
| H7 · supply-line weight · TE | −0.0485 | −0.1094 | 0.0034 | −0.0608 | 0.0519 |
| H7 · total cost · TE | −113.35 | −100.77 | 14.27 | 12.58 | 127.62 |
| H1 companion · inventory weight · T | 0.0238 | 0.0110 | 0.0325 | −0.0128 | 0.0087 |
| H4 companion · inventory weight · E | −0.0214 | 0.0220 | 0.0051 | 0.0434 | 0.0265 |
| H7 companion · inventory weight · TE | −0.0203 | −0.0456 | 0.0353 | −0.0253 | 0.0556 |

The most consistent operational findings were lower cost and lower order variance with the lesson: the estimates were negative in all three personas and in both squad splits for each. The bullwhip result was less stable. Among professionals, lesson minus control was +0.063 overall, with opposite signs across the two squads; this is not clear evidence that the lesson increases bullwhip. The cost interaction also switched from negative in undergraduates to slightly positive in professionals, with a professional estimate that was not distinguishable from zero in the original testing framework.

### Why the master’s average is near zero

| Supply-line contrast (α_N) | Undergraduate | Master’s | Professional | Master’s − undergraduate | Professional − undergraduate |
|---|---:|---:|---:|---:|---:|
| Lesson − control at 120 s | −0.0226 | 0.0551 | −0.0083 | 0.0777 | 0.0143 |
| Lesson − control at 8 s | −0.0712 | −0.0542 | −0.0049 | 0.0169 | 0.0663 |
| Lesson − control, both times, squad A | −0.0603 | −0.0283 | −0.0215 | 0.0319 | 0.0388 |
| Lesson − control, both times, squad B | −0.0313 | 0.0340 | 0.0108 | 0.0653 | 0.0421 |

For master’s personas, the lesson estimates have opposite signs at the two deadlines, so they cancel on average. The professionals instead show small estimates at both deadlines. In both independent squad splits, lesson minus control is less negative for each new persona than for the corresponding original undergraduates. The within-cohort, agent-clustered 95% intervals for the average lesson effect are original undergraduates [−0.0934, −0.0004]; master’s students [−0.0520, 0.0528]; supply-chain professionals [−0.0514, 0.0382]. These intervals are not confidence intervals for the cross-cohort differences.

## Audit, sensitivity and interpretation

- **Completeness:** Each new cohort contributed 9,984 weekly orders and 208 completed quizzes. Every team replayed through the engine with matching states. Each recorded order matched a participant’s explicit submission; all quiz records had corresponding submissions. All 32 transcripts per cohort used the pinned model and passed the repository’s tool-use audit. No order or answer was filled in.
- **Execution exceptions:** There were 24 master’s and 20 professional controller calls with Windows file-replacement errors, and 3 and 4 rejected inputs respectively. Not all failed calls were all-or-nothing. The append-only turns, not the batch confirmation text, established which decisions were recorded. One master’s team had all 196 records despite a stale “running” status. Six master’s teams and eight professional teams had leftover pending entries for already committed weeks. No raw records were changed; every recorded role-week was unique.
- **Screen exposure:** Two professional orders (week 2 distributors in blocks 08 and 09, 120 s + lesson) were submitted before a matching screen appeared in that agent’s transcript. Both are retained. As a post-run sensitivity check, removing those two whole blocks from **all three** cohorts gave lesson-minus-control α_N estimates of −0.047, +0.008 and −0.010 respectively. The cross-cohort lesson differences were +0.055 (master’s minus undergraduate) and +0.036 (professional minus undergraduate), versus +0.047 and +0.040 with all blocks. The main interpretation is unchanged.
- **Scope:** This is sensitivity of one model’s role-play, not evidence that human education or experience changes ordering. One agent played 6–7 participants within one role and condition. There was no concurrent fresh undergraduate cohort, and the baseline used different generic briefing language. The observed changes cannot be attributed solely to a degree or job label. The squad split is a check on dependence, not proof of reproducibility.

## Source tables

- **Original undergraduates:** [cell means](02_participants_2x2/results/cell_means.csv), [all tests, including nulls and Tobit checks](02_participants_2x2/results/hypothesis_tests.csv), [deadline-specific contrasts](02_participants_2x2/results/simple_effects.csv), [squad splits](02_participants_2x2/results/hypothesis_tests_by_squad.csv).
- **Master’s students:** [cell means](03_masters_2x2/results/cell_means.csv), [all tests, including nulls and Tobit checks](03_masters_2x2/results/hypothesis_tests.csv), [deadline-specific contrasts](03_masters_2x2/results/simple_effects.csv), [squad splits](03_masters_2x2/results/hypothesis_tests_by_squad.csv).
- **Supply-chain professionals:** [cell means](04_professionals_2x2/results/cell_means.csv), [all tests, including nulls and Tobit checks](04_professionals_2x2/results/hypothesis_tests.csv), [deadline-specific contrasts](04_professionals_2x2/results/simple_effects.csv), [squad splits](04_professionals_2x2/results/hypothesis_tests_by_squad.csv).
