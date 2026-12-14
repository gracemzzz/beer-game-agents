# Human study: research questions and hypotheses

**Status:** proposed design. Not preregistered, no human data collected. Sample size: [SAMPLE_SIZE.md](SAMPLE_SIZE.md).

## Design

2 × 2 between-chain factorial. Whole four-person chains are randomized; each participant plays one role for the whole game.

| Decision time | Control reading (E = 0) | Education (E = 1) |
|---|---|---|
| **Adequate** (T = 0) | adequate + control | adequate + education |
| **Tight deadline** (T = 1) | tight + control | tight + education |

- **T, decision time:** a binding (tight) deadline per weekly decision versus adequate time. Calibrate both in the feasibility pilot. The tight deadline should clearly bind and the adequate one clearly not.
- **E, education:** a short causal lesson on replenishment delays and outstanding orders, versus a matched control of the same length. Draft video scripts: [EDUCATION_VIDEO.md](EDUCATION_VIDEO.md).
- **Block:** one chain in each of the four cells, all with the same customer-demand path, run in the same session.
- **Game:** the rules in the main [README](../README.md#the-game). Customer demand is uniform 0–8 cases per week.

## RQ1: How does a binding decision-time constraint affect the bullwhip effect and supply-chain performance?

| | Hypothesis | Outcome | Level of measurement | Test (two-sided) |
|---|---|---|---|---|
| **H1** | Tight deadlines increase **pipeline underweighting**: players do not fully account for products already ordered but not yet received. | supply-line weight α_N; inventory weight α_I | individual participant | α_N: β_T > 0; α_I: β_T ≠ 0 |
| **H2** | Tight deadlines increase **total holding and backlog costs**. | total cost | entire supply chain | β_T > 0 |
| **H3** | Tight deadlines increase **(a) individual order variability** and **(b) the bullwhip ratio**. | order variance; bullwhip | entire supply chain | β_T > 0 for each |

## RQ2: If a binding decision-time constraint affects supply-chain performance, what are possible reasons and solutions? Potential intervention: education.

| | Hypothesis | Outcome | Level of measurement | Test (two-sided) |
|---|---|---|---|---|
| **H4** | Education **reduces pipeline underweighting**. | supply-line weight α_N; inventory weight α_I | individual participant | α_N: β_E < 0; α_I: β_E ≠ 0 |
| **H5** | Education **reduces total holding and backlog costs**. | total cost | entire supply chain | β_E < 0 |
| **H6** | Education reduces **(a) individual order variability** and **(b) the bullwhip ratio**. | order variance; bullwhip | entire supply chain | β_E < 0 for each |
| **H7** | Decision-time availability **moderates the effect of education** on replenishment decisions and supply-chain costs. | α_N; α_I; total cost | as above | β_TE ≠ 0 for each |

Every effect is a difference with a stated direction:

- **β_T** = tight deadline − adequate time, averaged over both readings.
- **β_E** = education − control reading, averaged over both decision times.
- **β_TE** = (tight + education − adequate + education) − (tight + control − adequate + control). This is the education effect under tight deadlines minus the education effect under adequate time.

## Outcomes

These match the definitions in [beergame/analysis.py](../beergame/analysis.py).

| Outcome | Definition | Unit |
|---|---|---|
| **α_N and α_I**, pipeline underweighting | As in Croson & Donohue (2006, Eq. 6, pp. 329–330). For each participant, fit by OLS over the scored weeks: order_t = α₀ + α_I·net inventory_{t−1} + α_R·orders received_t + α_S·shipment received_t + α_N·supply line_t + α_t·week + e. α_I is the **inventory weight** and α_N the **supply-line weight**; both are usually negative. A participant **underweights the supply line** when α_N > α_I: a case on order reduces the next order less than a case in stock does. Zero orders are kept. A zero-censored (Tobit) fit, matching the max{0, ·} in Eq. 6, is the sensitivity check. | change in order per case, two per participant |
| Share underweighting | Number of participants with α_N > α_I, with Croson & Donohue's two-sided sign test against 50%, reported for each cell | count, per cell |
| **Total cost** | Sum over the 4 roles and all scored weeks of 0.5 × inventory + 1 × backlog | cost units, one per chain |
| **Order variability** | Sample variance of each player's weekly orders, averaged over the chain's 4 players | cases², one per chain |
| **Bullwhip ratio** | Order variance of each upstream role divided by that of the adjacent downstream role (wholesaler/retailer, distributor/wholesaler, factory/distributor), averaged over the 3 links, as in Croson & Donohue (2006, section 3.2) | ratio, one per chain |

## Analysis

**Weights (H1, H4, H7):** Croson & Donohue (2006, footnote 7, p. 332) compared conditions on the individual α_I and α_N separately, so each weight gets its own model. One row per participant i in chain g and block b, for Y = α_N and Y = α_I:

Y_igb = β₀ + β_T·T_g + β_E·E_g + β_TE·T_g·E_g + λ_b + e_igb

- **α_N is the hypothesis's own test.** More underweighting means α_N rises (closer to zero): H1 predicts β_T > 0 and H4 predicts β_E < 0.
- **α_I is a companion test with no predicted direction.** It shows whether a change is specific to the supply line or a change in reacting to stock in general.

- T and E are **effect-coded** (−½ / +½). β_T and β_E are then main effects averaged over the other factor. With 0/1 coding, β_T would be the deadline effect in the control-reading cells only, and its variance would double.
- λ_b are block fixed effects. They absorb demand-path and session differences.
- The four players of a chain interact, so their weights are not independent. Standard errors are **clustered by chain**, with t tests on (number of chains − 1) degrees of freedom. The provisional design has 68 chains, above the roughly 50 clusters cluster-robust inference needs.
- **Robustness:** the same model on chain means of each weight, one row per chain. Hyndman & Embrey (2018) recommend reporting both the clustered and the averaged analysis.

**Chain outcomes (H2, H3, H5, H6, H7 on cost):** one row per chain: Y_gb = β₀ + β_T·T_g + β_E·E_g + β_TE·T_g·E_g + λ_b + ε_gb, with the same effect coding.

## Multiplicity

| Family | Tests | Correction |
|---|---|---|
| **Primary** | H1, H4 on the supply-line weight α_N | Holm, familywise α = .05. The sample size is planned at α = .025 per test. |
| Secondary | H2, H3a, H3b, H5, H6a, H6b | Holm within the family, α = .05 |
| Moderation | H7 on α_N, H7 on total cost | Holm within the family, α = .05. Exploratory: the planned sample detects only large interactions ([SAMPLE_SIZE.md](SAMPLE_SIZE.md#h7-moderation)). |
| Inventory weight | H1, H4, H7 on α_I | Holm within the family, α = .05. Companion tests; not powered separately. |

All results are reported, including null and opposite-direction results.

## Before main data collection

Freeze these and record them here: the deadline lengths, number of scored weeks, missing-decision and dropout rules, the estimator for the weights (OLS primary, Tobit check), the effect δ for α_N ([SAMPLE_SIZE.md](SAMPLE_SIZE.md)), the bullwhip denominator, and the families above.
