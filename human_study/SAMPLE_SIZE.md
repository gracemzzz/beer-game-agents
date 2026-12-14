# Sample size for the human study

**Answer (provisional):** **272 completed participants**, i.e. 68 four-person chains, 17 per cell, in 17 blocks of 16 people. This gives 80% power for each primary hypothesis, H1 and H4, on the supply-line weight α_N at the planning inputs below. **The effect δ = 0.10 is carried over from the earlier G plan and needs the project owner's confirmation** ([inputs](#inputs-for-the-supply-line-weight-α_n-h1-h4)). Keeping the earlier plan of 992 people would detect δ = 0.05 instead. Recruit more than the completed number to cover dropouts ([recruitment](#recruitment)). The 16-person feasibility pilot is separate and not counted.

Hypotheses and analysis: [HYPOTHESES.md](HYPOTHESES.md). Every number on this page comes from `python human_study/power.py`.

## Method

The calculation follows Hyndman & Embrey (2018), *Econometrics for Experiments*, Chapter 2 of *The Handbook of Behavioral Operations*.

| What the chapter says | How it is applied here |
|---|---|
| Do the power analysis **before** data collection, not post hoc (§2.2.3; Hoenig & Heisey 2001). | Done now, before the pilot. If pilot data are used to update σ or ρ, fix the new N before main collection starts. Never change N after seeing main-study results. |
| Subjects who interact repeatedly form a **cluster**. Size a cluster design with n\* = 2(t_{α/2} + t_β)²(σ/δ)²(1 + (m−1)ρ) per arm (§2.2.3, from List, Sadoff & Wagner 2011). | The four players of a chain interact for the whole game, so the chain is the cluster: m = 4. Treatments are assigned to whole chains. |
| Repeated decisions by the same subject are **not independent** observations (§2.3, §2.5). | The ~40 weekly orders of one player give one pair of weights (α_I, α_N). They are not 40 observations. |
| Use **t quantiles**. Cluster-robust inference needs many clusters, about 50, and t with (clusters − 1) degrees of freedom when there are few (§2.5.2.2). | t quantiles at the residual df of the chain-level model, 3K − 3. This is more conservative than the 4K − 1 of the clustered analysis. The design has 68 chains. |
| Precision rises with **var(T)**: put the treatment levels far apart (§2.2.3). | The tight deadline should clearly bind and the adequate time clearly not. Calibrate both in the pilot. |
| Assign a **predetermined, balanced** number to each cell. Random cell sizes cost power (§2.2.2). | Blocks of four chains, one per cell. |
| **Session effects** are best removed by design. Fixed effects absorb static session effects (§2.5; Fréchette 2012). | Each block runs within one session, so every session contains all four cells. Block fixed effects absorb session differences. |
| **Correct for multiple hypotheses** (§2.3.1.5, note 41: Holm 1979). | Primary family H1 + H4, planned at α = .05/2 = .025 per test. Holm is never less powerful. |
| Between- versus within-subject design (§2.2.2). | Between chains. Education cannot be unlearned, and a within-player deadline switch would add order effects. |

**Applying the formula to the 2 × 2 design.** With K chains per cell, N = 16K. A main effect (H1: tight − adequate; H4: education − control) compares the 8K people in one arm with the 8K in the other, so it needs n\* ≤ 8K. The interaction (H7) is a difference of differences of four cell means. Its variance is 4 times that of a main effect, so it needs 4n\* ≤ 8K. Because the degrees of freedom depend on K, the script searches for the smallest integer K that satisfies the formula. It then checks that K against exact noncentral-t power: the chosen K reaches 80% and K − 1 does not.

## Inputs for the supply-line weight α_N (H1, H4)

Pipeline underweighting is measured as in Croson & Donohue (2006): each participant's supply-line weight α_N and inventory weight α_I ([HYPOTHESES.md](HYPOTHESES.md#outcomes)). H1 and H4 are tested on α_N, so α_N sets the sample size. The α_I tests are companion tests and are not powered separately.

| Input | Value | Source |
|---|---|---|
| Effect δ | 0.10 for both β_T and β_E | **Provisional, needs the owner's confirmation.** Carried over from the owner's planning value for G (old repo `experiments/15_human_study/analysis/main_effects_power/assumptions.json`). If a treatment moves only the supply-line weight, a 0.10 change in α_N is the same 0.10 change in G. It is not an estimate: no study has measured a deadline or education effect on α_N. |
| Person SD σ of α_N | 0.20 | Rounded up from 0.193, the standard deviation of the 44 individual α_N in Croson & Donohue (2006, Appendix 1, baseline study). This is the largest of the human samples reviewed: Croson & Donohue's inventory-shown study 0.141; Sterman (1989, Table 4, α_S·β) 0.100; the 2022 UTD and Wisconsin replication data 0.142–0.188 (old repo's own OLS fits, Experiment 15 `h1_power_review/individual_coefficients.csv`). |
| Within-chain correlation ρ | 0.20 | Assumption |
| People per chain m | 4 | Fixed by the game |
| Power, α | 80% per test; α = .025 per primary test (familywise .05) | Convention; Holm/Bonferroni |

These SDs come from games of 22–48 weeks. A shorter game adds estimation noise and raises σ.

**Room to move.** Human α_N is already close to zero: −0.030 in Croson & Donohue (2006, p. 330), −0.088 in Sterman (1989, as cited there) and −0.002 to −0.040 in the replication data. Their α_I is about −0.14 to −0.26.
- **H4 (education):** has room. Full accounting would bring α_N down to α_I, about 0.2 below where it starts.
- **H1 (tight deadlines):** predicts α_N rises. From near zero, a rise of 0.10 would make it positive: players would order *more* when more is on order. A δ of 0.10 may therefore be optimistic for H1. Decide δ with this in mind.

## Worked example: H1

n\* = 2 × (2.2414 + 0.8416)² × (0.20 / 0.10)² × 1.60 = 2 × 9.505 × 4 × 1.60 = **121.7 people per arm**

Two arms give 243 people. Using t quantiles at df = 3K − 3 instead of normal ones raises this to **K = 17 chains per cell**, so N = 17 × 16 = **272**. Exact power at K = 17 is 0.824.

## Results for α_N

| Primary tests | α per test | Formula N (normal quantiles) | Chains per cell | Chains | People |
|---|---:|---:|---:|---:|---:|
| H1 only | .05 | 201 | 14 | 56 | 224 |
| **H1 + H4** | **.025** | 243 | **17** | **68** | **272** |
| H1 + H4 + H7 on α_N, if δ_TE = 0.20 | .0167 | 268 | 18 | 72 | 288 |
| H1 + H4 + H7 on α_N, if δ_TE = 0.10 | .0167 | 1,072 | 68 | 272 | 1,088 |

### H7 moderation

An interaction needs 4 times the sample of a main effect of the same size.

- **δ_TE = 0.20:** education lowers α_N by 0.20 with adequate time and by nothing under tight deadlines. This scenario fits the H4 planning value, because its average education effect is −0.10. Making H7 a third primary test would then need 288 people.
- **δ_TE = 0.10:** half that interaction needs 1,088 people.

With 272 people, H7 on α_N has 80% power only for interactions of 0.175 or larger at α = .05, or 0.194 at α = .025 (the stricter Holm step of the two H7 tests). It is therefore planned as exploratory. With 992 people the same numbers are 0.090 and 0.100.

## Sensitivity for H1 + H4 (α = .025 each)

People needed, by person SD σ and within-chain correlation ρ (δ = 0.10):

| σ | ρ = 0 | ρ = 0.1 | ρ = 0.2 | ρ = 0.3 |
|---:|---:|---:|---:|---:|
| 0.100 | 64 | 80 | 80 | 96 |
| 0.141 | 96 | 128 | 144 | 160 |
| 0.193 | 160 | 208 | 256 | 288 |
| **0.20** | 176 | 224 | **272** | 304 |
| 0.30 | 368 | 464 | 576 | 672 |
| 0.40 | 624 | 816 | 992 | 1,184 |

People needed, by effect δ (σ = 0.20, ρ = 0.20):

| δ | 0.025 | 0.05 | 0.075 | 0.10 | 0.15 |
|---|---:|---:|---:|---:|---:|
| People | 3,920 | 992 | 448 | 272 | 128 |

The required N grows with σ² and with 1/δ². These two inputs drive the answer, and neither is known for this human task.

## Chain-level outcomes (H2, H3, H5, H6)

Costs, order variability and bullwhip have one value per chain, so m = 1 and σ is the between-chain SD. No human estimate of a deadline or education effect on these outcomes exists, so no N is computed from them. Instead, here is what 17 chains per cell (272 people) can detect, with 80% power, in between-chain SD units (Cohen's d):

| Contrast | α = .05 | α = .025 | α = .05/6 (strictest Holm step, 6 secondary tests) |
|---|---:|---:|---:|
| Main effect (β_T or β_E) | 0.69 | 0.77 | 0.87 |
| Interaction (β_TE, H7 on cost) | 1.39 | 1.53 | 1.75 |

So the 272-person design powers only large secondary main effects, of about 0.87 SD or more. With 992 people (62 chains per cell) the strictest-step value would be 0.45 SD. For reference only, the old repo's AI role-play pilot (Experiment 14, B − A, 8 s minus 120 s) gave d ≈ 1.15 for total cost and d ≈ 0.80 for bullwhip. Those are AI results, not human evidence, and are not used as inputs.

## Recruitment

The counts above are **completed** participants in complete chains.

- **No-shows** before a session only reduce the number of chains that can start. Over-book each session.
- **In-game dropout** breaks the whole chain. If each player drops out independently with probability p, a chain survives with probability (1 − p)⁴. To expect 272 completed participants, assign:

| Dropout p (assumed, not measured) | Assign (for 272 completed) |
|---:|---:|
| 2% | 304 |
| 5% | 336 |
| 10% | 416 |

Decide before collection how a dropped chain is handled. Never fill in missing decisions or replace a poor performer.

## What would change the answer

- **The effect δ.** It is provisional (see [inputs](#inputs-for-the-supply-line-weight-α_n-h1-h4)). δ = 0.05 needs 992 people.
- **The pilot's estimate of σ or ρ.** See the sensitivity table. Update N before main collection only.
- **The primary family.** Using H1 alone at α = .05 needs 224 people. Adding H7 as primary needs 288 or more.
- **The secondary outcomes.** 272 people detect only large effects on costs, variability and bullwhip (0.87 SD at the strictest Holm step).
- **A shorter game**, which adds noise to each player's weights.

## References

- Hyndman, K. & Embrey, M. (2018). Econometrics for experiments. In K. Donohue, E. Katok & S. Leider (eds.), *The Handbook of Behavioral Operations*, ch. 2. Wiley.
- List, J.A., Sadoff, S. & Wagner, M. (2011). So you want to run an experiment, now what? *Experimental Economics* 14(4): 439–457.
- Croson, R. & Donohue, K. (2006). Behavioral causes of the bullwhip effect and the observed value of inventory information. *Management Science* 52(3): 323–336.
- Sterman, J.D. (1989). Modeling managerial behavior: misperceptions of feedback in a dynamic decision making experiment. *Management Science* 35(3): 321–339.
- Fréchette, G.R. (2012). Session-effects in the laboratory. *Experimental Economics* 15(3): 485–498.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics* 6: 65–70.
- Hoenig, J.M. & Heisey, D.M. (2001). The abuse of power. *The American Statistician* 55(1): 19–24.
