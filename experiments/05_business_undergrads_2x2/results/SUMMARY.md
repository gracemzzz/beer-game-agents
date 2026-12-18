# Results: 2 x 2 simulated business-school undergraduates (all majoring in business administration): decision time x education video (H1-H7)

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
| total_cost | 1095 | 1038 | 1218 | 1064 |
| holding_cost | 1084 | 1034 | 1179 | 1058 |
| backlog_cost | 11 | 3.308 | 39.54 | 6.231 |
| order_variance | 4.466 | 3.089 | 7.817 | 3.469 |
| bullwhip | 1.312 | 1.109 | 1.325 | 1.181 |
| bullwhip_vs_demand | 0.6656 | 0.4583 | 1.164 | 0.5144 |
| zero_order_share | 0.0625 | 0.03205 | 0.1278 | 0.03325 |
| alpha_N | -0.1151 | -0.1361 | -0.06231 | -0.1187 |
| alpha_I | -0.2505 | -0.2373 | -0.242 | -0.2219 |
| underweighting_share | 1 | 0.9808 | 1 | 0.9808 |
| alpha_N_tobit | -0.1364 | -0.154 | -0.1226 | -0.1403 |
| alpha_I_tobit | -0.2849 | -0.26 | -0.3278 | -0.2509 |

## Definitions

See the docstring at the top of `beergame/analysis.py`.
## Hypothesis tests (2 x 2)

> AI role-play by the configured model, not human data.

Effects (two-sided tests): **T** = tight - adequate time (averaged over videos); **E** = education - control video (averaged over decision times); **TE** = education effect at tight time - education effect at adequate time.
Pipeline underweighting follows Croson & Donohue (2006): alpha_N = supply-line weight, alpha_I = inventory weight from each participant's Eq. 6 regression; underweighting means alpha_N > alpha_I. Participant-level weights: chain-clustered standard errors, t on chains - 1 df. Chain-level outcomes: OLS with block fixed effects. p_holm is Holm-adjusted within the primary, secondary, moderation and inventory-weight families; sensitivity and robustness rows are not adjusted.

| hypothesis | family | outcome | level | effect | predicted_sign | estimate | se | df | p | p_holm | direction_as_predicted | n_rows | n_chains |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 (supply line) | primary | alpha_N | participant | T | + | 0.03512 | 0.01239 | 51 | 0.006563 | 0.006563 | True | 208 | 52 |
| H4 (supply line) | primary | alpha_N | participant | E | - | -0.03866 | 0.01239 | 51 | 0.00297 | 0.00594 | True | 208 | 52 |
| H2 | secondary | total_cost | chain | T | + | 74.88 | 14.05 | 36 | 5.456e-06 | 1.637e-05 | True | 52 | 52 |
| H3a | secondary | order_variance | chain | T | + | 1.865 | 0.4357 | 36 | 0.0001317 | 0.0002633 | True | 52 | 52 |
| H3b | secondary | bullwhip | chain | T | + | 0.04287 | 0.02853 | 36 | 0.1417 | 0.1417 | True | 52 | 52 |
| H5 | secondary | total_cost | chain | E | - | -105.8 | 14.05 | 36 | 6.62e-09 | 3.972e-08 | True | 52 | 52 |
| H6a | secondary | order_variance | chain | E | - | -2.863 | 0.4357 | 36 | 1.209e-07 | 6.045e-07 | True | 52 | 52 |
| H6b | secondary | bullwhip | chain | E | - | -0.173 | 0.02853 | 36 | 5.687e-07 | 2.275e-06 | True | 52 | 52 |
| H7 (supply line) | moderation | alpha_N | participant | TE | any | -0.03538 | 0.02478 | 51 | 0.1595 | 0.1595 | None | 208 | 52 |
| H7 (cost) | moderation | total_cost | chain | TE | any | -97.62 | 28.1 | 36 | 0.001353 | 0.002705 | None | 52 | 52 |
| H1 (inventory) | inventory weight | alpha_I | participant | T | any | 0.01197 | 0.01155 | 51 | 0.3049 | 0.6098 | None | 208 | 52 |
| H4 (inventory) | inventory weight | alpha_I | participant | E | any | 0.01667 | 0.01155 | 51 | 0.1549 | 0.4648 | None | 208 | 52 |
| H7 (inventory) | inventory weight | alpha_I | participant | TE | any | 0.006869 | 0.02309 | 51 | 0.7674 | 0.7674 | None | 208 | 52 |
| H1 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | T | + | 0.01373 | 0.01293 | 51 | 0.2934 |  | True | 208 | 52 |
| H4 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | E | - | -0.01768 | 0.01293 | 51 | 0.1777 |  | True | 208 | 52 |
| H7 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | TE | any | -8.513e-05 | 0.02587 | 51 | 0.9974 |  | None | 208 | 52 |
| H1 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | T | any | -0.01688 | 0.01293 | 51 | 0.1976 |  | None | 208 | 52 |
| H4 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | E | any | 0.0509 | 0.01293 | 51 | 0.0002508 |  | None | 208 | 52 |
| H7 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | TE | any | 0.052 | 0.02586 | 51 | 0.0496 |  | None | 208 | 52 |
| H1 (supply line) chain means | robustness | alpha_N | chain | T | + | 0.03512 | 0.0142 | 36 | 0.01827 |  | True | 52 | 52 |
| H4 (supply line) chain means | robustness | alpha_N | chain | E | - | -0.03866 | 0.0142 | 36 | 0.009931 |  | True | 52 | 52 |
| H7 (supply line) chain means | robustness | alpha_N | chain | TE | any | -0.03538 | 0.0284 | 36 | 0.221 |  | None | 52 | 52 |
| H1 (inventory) chain means | robustness | alpha_I | chain | T | any | 0.01197 | 0.01324 | 36 | 0.3719 |  | None | 52 | 52 |
| H4 (inventory) chain means | robustness | alpha_I | chain | E | any | 0.01667 | 0.01324 | 36 | 0.216 |  | None | 52 | 52 |
| H7 (inventory) chain means | robustness | alpha_I | chain | TE | any | 0.006869 | 0.02647 | 36 | 0.7968 |  | None | 52 | 52 |
| H1 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | T | + | 0.03512 | 0.02146 | 31 | 0.1119 |  | True | 208 | 52 |
| H4 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | E | - | -0.03866 | 0.02146 | 31 | 0.08141 |  | True | 208 | 52 |
| H7 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | TE | any | -0.03538 | 0.04293 | 31 | 0.4162 |  | None | 208 | 52 |
| H1 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | T | any | 0.01197 | 0.02592 | 31 | 0.6475 |  | None | 208 | 52 |
| H4 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | E | any | 0.01667 | 0.02592 | 31 | 0.5248 |  | None | 208 | 52 |
| H7 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | TE | any | 0.006869 | 0.05183 | 31 | 0.8954 |  | None | 208 | 52 |

## Supply-line underweighting (Croson & Donohue sign test)

All conditions: 206 of 208 participants have alpha_N > alpha_I; two-sided sign test p = 1.06e-58. Per condition: see the underweighting columns of the cell means.

## Cell means

AC = 120 s + control video; AE = 120 s + education video; TC = 8 s + control video; TE = 8 s + education video

| condition | label | T | E | chains | participants_fitted | underweighting_n | underweighting_share | sign_test_p | alpha_N | alpha_I | alpha_N_tobit | alpha_I_tobit | total_cost | order_variance | bullwhip | zero_order_share | quiz_score_mean | recalled_seconds_correct_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AC | 120 s + control video | 0 | 0 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.1151 | -0.2505 | -0.1364 | -0.2849 | 1095 | 4.466 | 1.312 | 0.0625 | 2.269 | 1 |
| AE | 120 s + education video | 0 | 1 | 13 | 52 | 51 | 0.9808 | 2.354e-14 | -0.1361 | -0.2373 | -0.154 | -0.26 | 1038 | 3.089 | 1.109 | 0.03205 | 2.846 | 1 |
| TC | 8 s + control video | 1 | 0 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.06231 | -0.242 | -0.1226 | -0.3278 | 1218 | 7.817 | 1.325 | 0.1278 | 2.115 | 1 |
| TE | 8 s + education video | 1 | 1 | 13 | 52 | 51 | 0.9808 | 2.354e-14 | -0.1187 | -0.2219 | -0.1403 | -0.2509 | 1064 | 3.469 | 1.181 | 0.03325 | 2.904 | 1 |

## Replication across independent agent sets

Each H1-H7 estimate computed separately within each squad's blocks. The two squads of a condition were played by entirely separate agents.

| hypothesis | outcome | effect | squad A | squad B |
|---|---|---|---|---|
| H1 (supply line) | alpha_N | T | 0.01099 | 0.06326 |
| H4 (supply line) | alpha_N | E | -0.0135 | -0.06801 |
| H2 | total_cost | T | 81.71 | 66.92 |
| H3a | order_variance | T | 1.267 | 2.564 |
| H3b | bullwhip | T | 0.01364 | 0.07698 |
| H5 | total_cost | E | -97.86 | -115.2 |
| H6a | order_variance | E | -2.437 | -3.36 |
| H6b | bullwhip | E | -0.09039 | -0.2695 |
| H7 (supply line) | alpha_N | TE | -0.04341 | -0.026 |
| H7 (cost) | total_cost | TE | -89.86 | -106.7 |
| H1 (inventory) | alpha_I | T | -0.01647 | 0.04515 |
| H4 (inventory) | alpha_I | E | 0.04447 | -0.01576 |
| H7 (inventory) | alpha_I | TE | -0.008162 | 0.0244 |
## Additional analysis: effects within each group

Not one of the planned tests. Each row compares two conditions only (first minus second), e.g. the deadline effect among control-video teams. Same models as above, restricted to those two conditions; p-values are not adjusted for multiple comparisons.

| comparison | outcome | level | estimate | se | df | p | n_rows | p_agent_clustered | estimate_squad_A | estimate_squad_B |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 s + control video minus 120 s + control video | alpha_N | participant | 0.05281 | 0.009899 | 25 | 1.572e-05 | 104 | 0.05776 | 0.0327 | 0.07627 |
| 8 s + control video minus 120 s + control video | alpha_I | participant | 0.008533 | 0.009781 | 25 | 0.3912 | 104 | 0.8045 | -0.01239 | 0.03294 |
| 8 s + control video minus 120 s + control video | total_cost | chain | 123.7 | 17.21 | 12 | 1.108e-05 | 26 |  | 126.6 | 120.3 |
| 8 s + control video minus 120 s + control video | order_variance | chain | 3.351 | 0.8103 | 12 | 0.001382 | 26 |  | 1.491 | 5.521 |
| 8 s + control video minus 120 s + control video | bullwhip | chain | 0.01329 | 0.02759 | 12 | 0.6387 | 26 |  | -0.05814 | 0.09661 |
| 8 s + education video minus 120 s + education video | alpha_N | participant | 0.01743 | 0.01533 | 25 | 0.2662 | 104 | 0.629 | -0.01071 | 0.05026 |
| 8 s + education video minus 120 s + education video | alpha_I | participant | 0.0154 | 0.01311 | 25 | 0.251 | 104 | 0.7109 | -0.02055 | 0.05735 |
| 8 s + education video minus 120 s + education video | total_cost | chain | 26.08 | 14 | 12 | 0.08724 | 26 |  | 36.79 | 13.58 |
| 8 s + education video minus 120 s + education video | order_variance | chain | 0.3798 | 0.3042 | 12 | 0.2356 | 26 |  | 1.043 | -0.3938 |
| 8 s + education video minus 120 s + education video | bullwhip | chain | 0.07245 | 0.02538 | 12 | 0.01448 | 26 |  | 0.08541 | 0.05734 |
| 120 s + education video minus 120 s + control video | alpha_N | participant | -0.02097 | 0.015 | 25 | 0.1743 | 104 | 0.5386 | 0.008203 | -0.05501 |
| 120 s + education video minus 120 s + control video | alpha_I | participant | 0.01324 | 0.01264 | 25 | 0.3049 | 104 | 0.7557 | 0.04855 | -0.02796 |
| 120 s + education video minus 120 s + control video | total_cost | chain | -57.04 | 15.53 | 12 | 0.003195 | 26 |  | -52.93 | -61.83 |
| 120 s + education video minus 120 s + control video | order_variance | chain | -1.377 | 0.3802 | 12 | 0.003501 | 26 |  | -2.213 | -0.4021 |
| 120 s + education video minus 120 s + control video | bullwhip | chain | -0.2026 | 0.02902 | 12 | 1.468e-05 | 26 |  | -0.1622 | -0.2498 |
| 8 s + education video minus 8 s + control video | alpha_N | participant | -0.05635 | 0.01497 | 25 | 0.0009074 | 104 | 0.06603 | -0.03521 | -0.08102 |
| 8 s + education video minus 8 s + control video | alpha_I | participant | 0.02011 | 0.01549 | 25 | 0.2062 | 104 | 0.5458 | 0.04039 | -0.003554 |
| 8 s + education video minus 8 s + control video | total_cost | chain | -154.7 | 25.27 | 12 | 5.177e-05 | 26 |  | -142.8 | -168.5 |
| 8 s + education video minus 8 s + control video | order_variance | chain | -4.348 | 0.8272 | 12 | 0.0002021 | 26 |  | -2.661 | -6.317 |
| 8 s + education video minus 8 s + control video | bullwhip | chain | -0.1435 | 0.05731 | 12 | 0.02775 | 26 |  | -0.01862 | -0.2891 |
