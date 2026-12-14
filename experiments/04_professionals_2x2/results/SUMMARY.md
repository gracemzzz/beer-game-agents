# Results: 2 x 2 simulated supply-chain professionals: decision time x education video (H1-H7)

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
| total_cost | 1137 | 1090 | 1126 | 1094 |
| holding_cost | 1129 | 1088 | 1112 | 1091 |
| backlog_cost | 8.077 | 1.538 | 13.77 | 2.692 |
| order_variance | 3.75 | 2.795 | 5.28 | 2.724 |
| bullwhip | 1.232 | 1.402 | 1.309 | 1.264 |
| bullwhip_vs_demand | 0.5593 | 0.4156 | 0.7886 | 0.4043 |
| zero_order_share | 0.02604 | 0.03165 | 0.07652 | 0.02684 |
| alpha_N | -0.1274 | -0.1357 | -0.1036 | -0.1085 |
| alpha_I | -0.2529 | -0.2655 | -0.238 | -0.2153 |
| underweighting_share | 0.9808 | 1 | 1 | 0.9615 |
| alpha_N_tobit | -0.1435 | -0.1599 | -0.118 | -0.1178 |
| alpha_I_tobit | -0.274 | -0.2997 | -0.2685 | -0.229 |

## Definitions

See the docstring at the top of `beergame/analysis.py`.
## Hypothesis tests (2 x 2)

> AI role-play by the configured model, not human data.

Effects (two-sided tests): **T** = tight - adequate time (averaged over videos); **E** = education - control video (averaged over decision times); **TE** = education effect at tight time - education effect at adequate time.
Pipeline underweighting follows Croson & Donohue (2006): alpha_N = supply-line weight, alpha_I = inventory weight from each participant's Eq. 6 regression; underweighting means alpha_N > alpha_I. Participant-level weights: chain-clustered standard errors, t on chains - 1 df. Chain-level outcomes: OLS with block fixed effects. p_holm is Holm-adjusted within the primary, secondary, moderation and inventory-weight families; sensitivity and robustness rows are not adjusted.

| hypothesis | family | outcome | level | effect | predicted_sign | estimate | se | df | p | p_holm | direction_as_predicted | n_rows | n_chains |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 (supply line) | primary | alpha_N | participant | T | + | 0.02542 | 0.01173 | 51 | 0.03487 | 0.06975 | True | 208 | 52 |
| H4 (supply line) | primary | alpha_N | participant | E | - | -0.006598 | 0.01173 | 51 | 0.5761 | 0.5761 | True | 208 | 52 |
| H2 | secondary | total_cost | chain | T | + | -3.519 | 7.878 | 36 | 0.6578 | 0.8295 | False | 52 | 52 |
| H3a | secondary | order_variance | chain | T | + | 0.73 | 0.2367 | 36 | 0.003907 | 0.01563 | True | 52 | 52 |
| H3b | secondary | bullwhip | chain | T | + | -0.03074 | 0.03726 | 36 | 0.4148 | 0.8295 | False | 52 | 52 |
| H5 | secondary | total_cost | chain | E | - | -39.83 | 7.878 | 36 | 1.268e-05 | 6.342e-05 | True | 52 | 52 |
| H6a | secondary | order_variance | chain | E | - | -1.755 | 0.2367 | 36 | 9.434e-09 | 5.66e-08 | True | 52 | 52 |
| H6b | secondary | bullwhip | chain | E | - | 0.06282 | 0.03726 | 36 | 0.1004 | 0.3012 | False | 52 | 52 |
| H7 (supply line) | moderation | alpha_N | participant | TE | any | 0.003393 | 0.02345 | 51 | 0.8855 | 0.8855 | None | 208 | 52 |
| H7 (cost) | moderation | total_cost | chain | TE | any | 14.27 | 15.76 | 36 | 0.3712 | 0.7423 | None | 52 | 52 |
| H1 (inventory) | inventory weight | alpha_I | participant | T | any | 0.03249 | 0.01005 | 51 | 0.002146 | 0.006439 | None | 208 | 52 |
| H4 (inventory) | inventory weight | alpha_I | participant | E | any | 0.005083 | 0.01005 | 51 | 0.6152 | 0.6152 | None | 208 | 52 |
| H7 (inventory) | inventory weight | alpha_I | participant | TE | any | 0.03528 | 0.0201 | 51 | 0.08519 | 0.1704 | None | 208 | 52 |
| H1 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | T | + | 0.0339 | 0.0116 | 51 | 0.005172 |  | True | 207 | 52 |
| H4 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | E | - | -0.008198 | 0.01156 | 51 | 0.4814 |  | True | 207 | 52 |
| H7 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | TE | any | 0.01638 | 0.02312 | 51 | 0.4817 |  | None | 207 | 52 |
| H1 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | T | any | 0.03862 | 0.01062 | 51 | 0.0006436 |  | None | 207 | 52 |
| H4 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | E | any | 0.006358 | 0.0106 | 51 | 0.5515 |  | None | 207 | 52 |
| H7 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | TE | any | 0.06414 | 0.02122 | 51 | 0.003915 |  | None | 207 | 52 |
| H1 (supply line) chain means | robustness | alpha_N | chain | T | + | 0.02542 | 0.01344 | 36 | 0.06669 |  | True | 52 | 52 |
| H4 (supply line) chain means | robustness | alpha_N | chain | E | - | -0.006598 | 0.01344 | 36 | 0.6265 |  | True | 52 | 52 |
| H7 (supply line) chain means | robustness | alpha_N | chain | TE | any | 0.003393 | 0.02688 | 36 | 0.9003 |  | None | 52 | 52 |
| H1 (inventory) chain means | robustness | alpha_I | chain | T | any | 0.03249 | 0.01152 | 36 | 0.007744 |  | None | 52 | 52 |
| H4 (inventory) chain means | robustness | alpha_I | chain | E | any | 0.005083 | 0.01152 | 36 | 0.6617 |  | None | 52 | 52 |
| H7 (inventory) chain means | robustness | alpha_I | chain | TE | any | 0.03528 | 0.02304 | 36 | 0.1344 |  | None | 52 | 52 |
| H1 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | T | + | 0.02542 | 0.02198 | 31 | 0.2563 |  | True | 208 | 52 |
| H4 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | E | - | -0.006598 | 0.02198 | 31 | 0.766 |  | True | 208 | 52 |
| H7 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | TE | any | 0.003393 | 0.04396 | 31 | 0.939 |  | None | 208 | 52 |
| H1 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | T | any | 0.03249 | 0.02449 | 31 | 0.1942 |  | None | 208 | 52 |
| H4 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | E | any | 0.005083 | 0.02449 | 31 | 0.8369 |  | None | 208 | 52 |
| H7 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | TE | any | 0.03528 | 0.04897 | 31 | 0.4767 |  | None | 208 | 52 |

## Supply-line underweighting (Croson & Donohue sign test)

All conditions: 205 of 208 participants have alpha_N > alpha_I; two-sided sign test p = 7.29e-57. Per condition: see the underweighting columns of the cell means.

## Cell means

AC = 120 s + control video; AE = 120 s + education video; TC = 8 s + control video; TE = 8 s + education video

| condition | label | T | E | chains | participants_fitted | underweighting_n | underweighting_share | sign_test_p | alpha_N | alpha_I | alpha_N_tobit | alpha_I_tobit | total_cost | order_variance | bullwhip | zero_order_share | quiz_score_mean | recalled_seconds_correct_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AC | 120 s + control video | 0 | 0 | 13 | 52 | 51 | 0.9808 | 2.354e-14 | -0.1274 | -0.2529 | -0.1435 | -0.274 | 1137 | 3.75 | 1.232 | 0.02604 | 2.596 | 1 |
| AE | 120 s + education video | 0 | 1 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.1357 | -0.2655 | -0.1599 | -0.2997 | 1090 | 2.795 | 1.402 | 0.03165 | 2.981 | 1 |
| TC | 8 s + control video | 1 | 0 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.1036 | -0.238 | -0.1188 | -0.2685 | 1126 | 5.28 | 1.309 | 0.07652 | 2.635 | 1 |
| TE | 8 s + education video | 1 | 1 | 13 | 52 | 50 | 0.9615 | 6.124e-13 | -0.1085 | -0.2153 | -0.1178 | -0.229 | 1094 | 2.724 | 1.264 | 0.02684 | 2.962 | 1 |

## Replication across independent agent sets

Each H1-H7 estimate computed separately within each squad's blocks. The two squads of a condition were played by entirely separate agents.

| hypothesis | outcome | effect | squad A | squad B |
|---|---|---|---|---|
| H1 (supply line) | alpha_N | T | 0.01763 | 0.03451 |
| H4 (supply line) | alpha_N | E | -0.02151 | 0.0108 |
| H2 | total_cost | T | -15.75 | 10.75 |
| H3a | order_variance | T | 0.1581 | 1.397 |
| H3b | bullwhip | T | -0.1063 | 0.05739 |
| H5 | total_cost | E | -53.75 | -23.58 |
| H6a | order_variance | E | -1.492 | -2.062 |
| H6b | bullwhip | E | 0.1976 | -0.09438 |
| H7 (supply line) | alpha_N | TE | 0.009545 | -0.003783 |
| H7 (cost) | total_cost | TE | 40.93 | -16.83 |
| H1 (inventory) | alpha_I | T | 0.03268 | 0.03228 |
| H4 (inventory) | alpha_I | E | -0.00883 | 0.02131 |
| H7 (inventory) | alpha_I | TE | 0.03266 | 0.03834 |
## Additional analysis: effects within each group

Not one of the planned tests. Each row compares two conditions only (first minus second), e.g. the deadline effect among control-video teams. Same models as above, restricted to those two conditions; p-values are not adjusted for multiple comparisons.

| comparison | outcome | level | estimate | se | df | p | n_rows | p_agent_clustered | estimate_squad_A | estimate_squad_B |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 s + control video minus 120 s + control video | alpha_N | participant | 0.02372 | 0.01289 | 25 | 0.07762 | 104 | 0.5381 | 0.01285 | 0.0364 |
| 8 s + control video minus 120 s + control video | alpha_I | participant | 0.01485 | 0.01076 | 25 | 0.1795 | 104 | 0.7511 | 0.01635 | 0.01311 |
| 8 s + control video minus 120 s + control video | total_cost | chain | -10.65 | 12.93 | 12 | 0.4262 | 26 |  | -36.21 | 19.17 |
| 8 s + control video minus 120 s + control video | order_variance | chain | 1.53 | 0.4404 | 12 | 0.004591 | 26 |  | 0.5862 | 2.632 |
| 8 s + control video minus 120 s + control video | bullwhip | chain | 0.07692 | 0.0253 | 12 | 0.01026 | 26 |  | 0.07937 | 0.07407 |
| 8 s + education video minus 120 s + education video | alpha_N | participant | 0.02712 | 0.01479 | 25 | 0.07863 | 104 | 0.3087 | 0.0224 | 0.03262 |
| 8 s + education video minus 120 s + education video | alpha_I | participant | 0.05013 | 0.01393 | 25 | 0.001373 | 104 | 0.03756 | 0.04901 | 0.05145 |
| 8 s + education video minus 120 s + education video | total_cost | chain | 3.615 | 5.912 | 12 | 0.5522 | 26 |  | 4.714 | 2.333 |
| 8 s + education video minus 120 s + education video | order_variance | chain | -0.07034 | 0.115 | 12 | 0.552 | 26 |  | -0.27 | 0.1626 |
| 8 s + education video minus 120 s + education video | bullwhip | chain | -0.1384 | 0.05729 | 12 | 0.03256 | 26 |  | -0.2919 | 0.04072 |
| 120 s + education video minus 120 s + control video | alpha_N | participant | -0.008294 | 0.019 | 25 | 0.6662 | 104 | 0.7648 | -0.02629 | 0.0127 |
| 120 s + education video minus 120 s + control video | alpha_I | participant | -0.01256 | 0.01565 | 25 | 0.4299 | 104 | 0.7397 | -0.02516 | 0.002145 |
| 120 s + education video minus 120 s + control video | total_cost | chain | -46.96 | 13.81 | 12 | 0.005276 | 26 |  | -74.21 | -15.17 |
| 120 s + education video minus 120 s + control video | order_variance | chain | -0.9548 | 0.2363 | 12 | 0.001639 | 26 |  | -1.064 | -0.8277 |
| 120 s + education video minus 120 s + control video | bullwhip | chain | 0.1705 | 0.07224 | 12 | 0.03605 | 26 |  | 0.3832 | -0.07771 |
| 8 s + education video minus 8 s + control video | alpha_N | participant | -0.004901 | 0.008746 | 25 | 0.5802 | 104 | 0.8963 | -0.01674 | 0.008913 |
| 8 s + education video minus 8 s + control video | alpha_I | participant | 0.02272 | 0.007252 | 25 | 0.004373 | 104 | 0.5307 | 0.007499 | 0.04048 |
| 8 s + education video minus 8 s + control video | total_cost | chain | -32.69 | 10.47 | 12 | 0.008833 | 26 |  | -33.29 | -32 |
| 8 s + education video minus 8 s + control video | order_variance | chain | -2.556 | 0.39 | 12 | 2.72e-05 | 26 |  | -1.92 | -3.297 |
| 8 s + education video minus 8 s + control video | bullwhip | chain | -0.04484 | 0.03314 | 12 | 0.201 | 26 |  | 0.01192 | -0.1111 |
