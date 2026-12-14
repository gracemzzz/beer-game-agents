# Results: 2 x 2 simulated undergraduate participants: decision time x education video (H1-H7)

## Chains

| condition | complete |
|---|---|
| AC | 13 |
| AE | 13 |
| TC | 13 |
| TE | 13 |

Model: `claude-opus-5-5` (anthropic)
Weeks per chain: 48. Memory: full_conversation. Regression window: weeks 1-46.

## Condition means (mean over complete chains)

AC = 120 s + control video; AE = 120 s + education video; TC = 8 s + control video; TE = 8 s + education video

| outcome | AC | AE | TC | TE |
|---|---|---|---|---|
| total_cost | 1085 | 1062 | 1168 | 1032 |
| holding_cost | 1075 | 1058 | 1151 | 1027 |
| backlog_cost | 9.308 | 4.462 | 16.62 | 4.692 |
| order_variance | 4.406 | 3.259 | 5.779 | 3.441 |
| bullwhip | 1.33 | 1.214 | 1.377 | 1.121 |
| bullwhip_vs_demand | 0.6535 | 0.4866 | 0.8623 | 0.5114 |
| zero_order_share | 0.0625 | 0.03325 | 0.07532 | 0.03966 |
| alpha_N | -0.1256 | -0.1482 | -0.06488 | -0.136 |
| alpha_I | -0.2571 | -0.2683 | -0.2231 | -0.2547 |
| underweighting_share | 1 | 1 | 0.9808 | 1 |
| alpha_N_tobit | -0.1652 | -0.1652 | -0.1033 | -0.1556 |
| alpha_I_tobit | -0.3109 | -0.2917 | -0.2753 | -0.2809 |

## Definitions

See the docstring at the top of `beergame/analysis.py`.
## Hypothesis tests (2 x 2)

> AI role-play by the configured model, not human data.

Effects (two-sided tests): **T** = tight - adequate time (averaged over videos); **E** = education - control video (averaged over decision times); **TE** = education effect at tight time - education effect at adequate time.
Pipeline underweighting follows Croson & Donohue (2006): alpha_N = supply-line weight, alpha_I = inventory weight from each participant's Eq. 6 regression; underweighting means alpha_N > alpha_I. Participant-level weights: chain-clustered standard errors, t on chains - 1 df. Chain-level outcomes: OLS with block fixed effects. p_holm is Holm-adjusted within the primary, secondary, moderation and inventory-weight families; sensitivity and robustness rows are not adjusted.

| hypothesis | family | outcome | level | effect | predicted_sign | estimate | se | df | p | p_holm | direction_as_predicted | n_rows | n_chains |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 (supply line) | primary | alpha_N | participant | T | + | 0.03648 | 0.01456 | 51 | 0.01547 | 0.01547 | True | 208 | 52 |
| H4 (supply line) | primary | alpha_N | participant | E | - | -0.04689 | 0.01456 | 51 | 0.002233 | 0.004466 | True | 208 | 52 |
| H2 | secondary | total_cost | chain | T | + | 26.29 | 13.82 | 36 | 0.06521 | 0.1304 | True | 52 | 52 |
| H3a | secondary | order_variance | chain | T | + | 0.777 | 0.2727 | 36 | 0.007209 | 0.02163 | True | 52 | 52 |
| H3b | secondary | bullwhip | chain | T | + | -0.02346 | 0.03378 | 36 | 0.4917 | 0.4917 | False | 52 | 52 |
| H5 | secondary | total_cost | chain | E | - | -79.44 | 13.82 | 36 | 1.512e-06 | 7.559e-06 | True | 52 | 52 |
| H6a | secondary | order_variance | chain | E | - | -1.743 | 0.2727 | 36 | 2.1e-07 | 1.26e-06 | True | 52 | 52 |
| H6b | secondary | bullwhip | chain | E | - | -0.1864 | 0.03378 | 36 | 3.062e-06 | 1.225e-05 | True | 52 | 52 |
| H7 (supply line) | moderation | alpha_N | participant | TE | any | -0.04854 | 0.02912 | 51 | 0.1017 | 0.1017 | None | 208 | 52 |
| H7 (cost) | moderation | total_cost | chain | TE | any | -113.3 | 27.64 | 36 | 0.0002248 | 0.0004496 | None | 52 | 52 |
| H1 (inventory) | inventory weight | alpha_I | participant | T | any | 0.02379 | 0.01205 | 51 | 0.05368 | 0.161 | None | 208 | 52 |
| H4 (inventory) | inventory weight | alpha_I | participant | E | any | -0.02141 | 0.01205 | 51 | 0.08142 | 0.1628 | None | 208 | 52 |
| H7 (inventory) | inventory weight | alpha_I | participant | TE | any | -0.02029 | 0.02409 | 51 | 0.4036 | 0.4036 | None | 208 | 52 |
| H1 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | T | + | 0.03573 | 0.01555 | 51 | 0.02568 |  | True | 208 | 52 |
| H4 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | E | - | -0.02613 | 0.01555 | 51 | 0.09897 |  | True | 208 | 52 |
| H7 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | TE | any | -0.0524 | 0.03109 | 51 | 0.09804 |  | None | 208 | 52 |
| H1 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | T | any | 0.02322 | 0.01442 | 51 | 0.1135 |  | None | 208 | 52 |
| H4 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | E | any | 0.006863 | 0.01442 | 51 | 0.6361 |  | None | 208 | 52 |
| H7 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | TE | any | -0.0248 | 0.02883 | 51 | 0.3937 |  | None | 208 | 52 |
| H1 (supply line) chain means | robustness | alpha_N | chain | T | + | 0.03648 | 0.01669 | 36 | 0.03543 |  | True | 52 | 52 |
| H4 (supply line) chain means | robustness | alpha_N | chain | E | - | -0.04689 | 0.01669 | 36 | 0.007983 |  | True | 52 | 52 |
| H7 (supply line) chain means | robustness | alpha_N | chain | TE | any | -0.04854 | 0.03338 | 36 | 0.1546 |  | None | 52 | 52 |
| H1 (inventory) chain means | robustness | alpha_I | chain | T | any | 0.02379 | 0.01381 | 36 | 0.09346 |  | None | 52 | 52 |
| H4 (inventory) chain means | robustness | alpha_I | chain | E | any | -0.02141 | 0.01381 | 36 | 0.1297 |  | None | 52 | 52 |
| H7 (inventory) chain means | robustness | alpha_I | chain | TE | any | -0.02029 | 0.02762 | 36 | 0.4672 |  | None | 52 | 52 |
| H1 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | T | + | 0.03648 | 0.02282 | 31 | 0.12 |  | True | 208 | 52 |
| H4 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | E | - | -0.04689 | 0.02282 | 31 | 0.0484 |  | True | 208 | 52 |
| H7 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | TE | any | -0.04854 | 0.04563 | 31 | 0.2957 |  | None | 208 | 52 |
| H1 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | T | any | 0.02379 | 0.02459 | 31 | 0.3408 |  | None | 208 | 52 |
| H4 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | E | any | -0.02141 | 0.02459 | 31 | 0.3906 |  | None | 208 | 52 |
| H7 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | TE | any | -0.02029 | 0.04918 | 31 | 0.6828 |  | None | 208 | 52 |

## Supply-line underweighting (Croson & Donohue sign test)

All conditions: 207 of 208 participants have alpha_N > alpha_I; two-sided sign test p = 1.02e-60. Per condition: see the underweighting columns of the cell means.

## Cell means

AC = 120 s + control video; AE = 120 s + education video; TC = 8 s + control video; TE = 8 s + education video

| condition | label | T | E | chains | participants_fitted | underweighting_n | underweighting_share | sign_test_p | alpha_N | alpha_I | alpha_N_tobit | alpha_I_tobit | total_cost | order_variance | bullwhip | zero_order_share | quiz_score_mean | recalled_seconds_correct_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AC | 120 s + control video | 0 | 0 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.1256 | -0.2571 | -0.1652 | -0.3109 | 1085 | 4.406 | 1.33 | 0.0625 | 1.962 | 1 |
| AE | 120 s + education video | 0 | 1 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.1482 | -0.2683 | -0.1652 | -0.2917 | 1062 | 3.259 | 1.214 | 0.03325 | 2.962 | 1 |
| TC | 8 s + control video | 1 | 0 | 13 | 52 | 51 | 0.9808 | 2.354e-14 | -0.06488 | -0.2231 | -0.1033 | -0.2753 | 1168 | 5.779 | 1.377 | 0.07532 | 1.846 | 1 |
| TE | 8 s + education video | 1 | 1 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.136 | -0.2547 | -0.1556 | -0.2809 | 1032 | 3.441 | 1.121 | 0.03966 | 2.962 | 1 |

## Replication across independent agent sets

Each H1-H7 estimate computed separately within each squad's blocks. The two squads of a condition were played by entirely separate agents.

| hypothesis | outcome | effect | squad A | squad B |
|---|---|---|---|---|
| H1 (supply line) | alpha_N | T | 0.07393 | -0.007213 |
| H4 (supply line) | alpha_N | E | -0.06028 | -0.03126 |
| H2 | total_cost | T | 52.57 | -4.375 |
| H3a | order_variance | T | 1.12 | 0.3773 |
| H3b | bullwhip | T | 0.1087 | -0.1777 |
| H5 | total_cost | E | -68.79 | -91.88 |
| H6a | order_variance | E | -1.867 | -1.598 |
| H6b | bullwhip | E | -0.1995 | -0.1711 |
| H7 (supply line) | alpha_N | TE | -0.1268 | 0.04275 |
| H7 (cost) | total_cost | TE | -103 | -125.4 |
| H1 (inventory) | alpha_I | T | 0.039 | 0.006047 |
| H4 (inventory) | alpha_I | E | -0.03863 | -0.001322 |
| H7 (inventory) | alpha_I | TE | -0.1085 | 0.08258 |
## Additional analysis: effects within each group

Not one of the planned tests. Each row compares two conditions only (first minus second), e.g. the deadline effect among control-video teams. Same models as above, restricted to those two conditions; p-values are not adjusted for multiple comparisons.

| comparison | outcome | level | estimate | se | df | p | n_rows | p_agent_clustered | estimate_squad_A | estimate_squad_B |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 s + control video minus 120 s + control video | alpha_N | participant | 0.06075 | 0.01981 | 25 | 0.005146 | 104 | 0.1117 | 0.1373 | -0.02859 |
| 8 s + control video minus 120 s + control video | alpha_I | participant | 0.03394 | 0.01624 | 25 | 0.04697 | 104 | 0.3695 | 0.09323 | -0.03524 |
| 8 s + control video minus 120 s + control video | total_cost | chain | 82.96 | 16.21 | 12 | 0.0002544 | 26 |  | 104.1 | 58.33 |
| 8 s + control video minus 120 s + control video | order_variance | chain | 1.373 | 0.2953 | 12 | 0.0005624 | 26 |  | 1.475 | 1.253 |
| 8 s + control video minus 120 s + control video | bullwhip | chain | 0.04665 | 0.05677 | 12 | 0.4272 | 26 |  | 0.1612 | -0.087 |
| 8 s + education video minus 120 s + education video | alpha_N | participant | 0.01221 | 0.01274 | 25 | 0.3469 | 104 | 0.6991 | 0.01054 | 0.01416 |
| 8 s + education video minus 120 s + education video | alpha_I | participant | 0.01365 | 0.01096 | 25 | 0.2246 | 104 | 0.7056 | -0.01523 | 0.04733 |
| 8 s + education video minus 120 s + education video | total_cost | chain | -30.38 | 15.61 | 12 | 0.07533 | 26 |  | 1.071 | -67.08 |
| 8 s + education video minus 120 s + education video | order_variance | chain | 0.1814 | 0.3516 | 12 | 0.6153 | 26 |  | 0.7645 | -0.4989 |
| 8 s + education video minus 120 s + education video | bullwhip | chain | -0.09358 | 0.05405 | 12 | 0.109 | 26 |  | 0.05626 | -0.2684 |
| 120 s + education video minus 120 s + control video | alpha_N | participant | -0.02261 | 0.02008 | 25 | 0.2707 | 104 | 0.4007 | 0.00312 | -0.05264 |
| 120 s + education video minus 120 s + control video | alpha_I | participant | -0.01127 | 0.0156 | 25 | 0.4769 | 104 | 0.7302 | 0.0156 | -0.04261 |
| 120 s + education video minus 120 s + control video | total_cost | chain | -22.77 | 17.97 | 12 | 0.2293 | 26 |  | -17.29 | -29.17 |
| 120 s + education video minus 120 s + control video | order_variance | chain | -1.147 | 0.466 | 12 | 0.02993 | 26 |  | -1.512 | -0.7216 |
| 120 s + education video minus 120 s + control video | bullwhip | chain | -0.1163 | 0.02859 | 12 | 0.001564 | 26 |  | -0.147 | -0.08036 |
| 8 s + education video minus 8 s + control video | alpha_N | participant | -0.07116 | 0.01584 | 25 | 0.0001388 | 104 | 0.07207 | -0.1237 | -0.00989 |
| 8 s + education video minus 8 s + control video | alpha_I | participant | -0.03156 | 0.01669 | 25 | 0.07029 | 104 | 0.4402 | -0.09286 | 0.03997 |
| 8 s + education video minus 8 s + control video | total_cost | chain | -136.1 | 20.07 | 12 | 1.95e-05 | 26 |  | -120.3 | -154.6 |
| 8 s + education video minus 8 s + control video | order_variance | chain | -2.338 | 0.2869 | 12 | 3.106e-06 | 26 |  | -2.222 | -2.474 |
| 8 s + education video minus 8 s + control video | bullwhip | chain | -0.2565 | 0.02568 | 12 | 3.633e-07 | 26 |  | -0.252 | -0.2618 |
