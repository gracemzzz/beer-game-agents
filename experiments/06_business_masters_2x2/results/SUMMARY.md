# Results: 2 x 2 simulated business-school master's students (all studying business administration): decision time x education video (H1-H7)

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
| total_cost | 1045 | 998.9 | 1130 | 1032 |
| holding_cost | 1035 | 990.9 | 1118 | 1030 |
| backlog_cost | 10.08 | 8 | 12.54 | 1.615 |
| order_variance | 4.029 | 3.064 | 4.862 | 3.063 |
| bullwhip | 1.254 | 1.183 | 1.31 | 1.047 |
| bullwhip_vs_demand | 0.6024 | 0.4566 | 0.7224 | 0.4543 |
| zero_order_share | 0.05128 | 0.03125 | 0.05489 | 0.03646 |
| alpha_N | -0.147 | -0.1407 | -0.1218 | -0.1261 |
| alpha_I | -0.2611 | -0.2445 | -0.2603 | -0.2367 |
| underweighting_share | 1 | 1 | 0.9808 | 1 |
| alpha_N_tobit | -0.1622 | -0.1509 | -0.1532 | -0.1371 |
| alpha_I_tobit | -0.285 | -0.2601 | -0.3029 | -0.2532 |

## Definitions

See the docstring at the top of `beergame/analysis.py`.
## Hypothesis tests (2 x 2)

> AI role-play by the configured model, not human data.

Effects (two-sided tests): **T** = tight - adequate time (averaged over videos); **E** = education - control video (averaged over decision times); **TE** = education effect at tight time - education effect at adequate time.
Pipeline underweighting follows Croson & Donohue (2006): alpha_N = supply-line weight, alpha_I = inventory weight from each participant's Eq. 6 regression; underweighting means alpha_N > alpha_I. Participant-level weights: chain-clustered standard errors, t on chains - 1 df. Chain-level outcomes: OLS with block fixed effects. p_holm is Holm-adjusted within the primary, secondary, moderation and inventory-weight families; sensitivity and robustness rows are not adjusted.

| hypothesis | family | outcome | level | effect | predicted_sign | estimate | se | df | p | p_holm | direction_as_predicted | n_rows | n_chains |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 (supply line) | primary | alpha_N | participant | T | + | 0.01985 | 0.01354 | 51 | 0.1489 | 0.2978 | True | 208 | 52 |
| H4 (supply line) | primary | alpha_N | participant | E | - | 0.0009927 | 0.01354 | 51 | 0.9419 | 0.9419 | False | 208 | 52 |
| H2 | secondary | total_cost | chain | T | + | 59.12 | 13.06 | 36 | 6.346e-05 | 0.0001904 | True | 52 | 52 |
| H3a | secondary | order_variance | chain | T | + | 0.4156 | 0.2584 | 36 | 0.1165 | 0.233 | True | 52 | 52 |
| H3b | secondary | bullwhip | chain | T | + | -0.03964 | 0.03243 | 36 | 0.2295 | 0.233 | False | 52 | 52 |
| H5 | secondary | total_cost | chain | E | - | -72.19 | 13.06 | 36 | 2.987e-06 | 1.792e-05 | True | 52 | 52 |
| H6a | secondary | order_variance | chain | E | - | -1.382 | 0.2584 | 36 | 5.167e-06 | 2.584e-05 | True | 52 | 52 |
| H6b | secondary | bullwhip | chain | E | - | -0.1673 | 0.03243 | 36 | 9.209e-06 | 3.683e-05 | True | 52 | 52 |
| H7 (supply line) | moderation | alpha_N | participant | TE | any | -0.01063 | 0.02709 | 51 | 0.6964 | 0.6964 | None | 208 | 52 |
| H7 (cost) | moderation | total_cost | chain | TE | any | -52.85 | 26.13 | 36 | 0.05058 | 0.1012 | None | 52 | 52 |
| H1 (inventory) | inventory weight | alpha_I | participant | T | any | 0.004313 | 0.01112 | 51 | 0.6997 | 1 | None | 208 | 52 |
| H4 (inventory) | inventory weight | alpha_I | participant | E | any | 0.02005 | 0.01112 | 51 | 0.07721 | 0.2316 | None | 208 | 52 |
| H7 (inventory) | inventory weight | alpha_I | participant | TE | any | 0.007014 | 0.02224 | 51 | 0.7537 | 1 | None | 208 | 52 |
| H1 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | T | + | 0.01136 | 0.01418 | 51 | 0.4267 |  | True | 208 | 52 |
| H4 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | E | - | 0.01371 | 0.01418 | 51 | 0.3383 |  | False | 208 | 52 |
| H7 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | TE | any | 0.004862 | 0.02836 | 51 | 0.8646 |  | None | 208 | 52 |
| H1 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | T | any | -0.005474 | 0.01154 | 51 | 0.6372 |  | None | 208 | 52 |
| H4 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | E | any | 0.03732 | 0.01154 | 51 | 0.002141 |  | None | 208 | 52 |
| H7 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | TE | any | 0.0247 | 0.02308 | 51 | 0.2896 |  | None | 208 | 52 |
| H1 (supply line) chain means | robustness | alpha_N | chain | T | + | 0.01985 | 0.01553 | 36 | 0.2092 |  | True | 52 | 52 |
| H4 (supply line) chain means | robustness | alpha_N | chain | E | - | 0.0009927 | 0.01553 | 36 | 0.9494 |  | False | 52 | 52 |
| H7 (supply line) chain means | robustness | alpha_N | chain | TE | any | -0.01063 | 0.03105 | 36 | 0.7341 |  | None | 52 | 52 |
| H1 (inventory) chain means | robustness | alpha_I | chain | T | any | 0.004313 | 0.01274 | 36 | 0.737 |  | None | 52 | 52 |
| H4 (inventory) chain means | robustness | alpha_I | chain | E | any | 0.02005 | 0.01274 | 36 | 0.1244 |  | None | 52 | 52 |
| H7 (inventory) chain means | robustness | alpha_I | chain | TE | any | 0.007014 | 0.02549 | 36 | 0.7848 |  | None | 52 | 52 |
| H1 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | T | + | 0.01985 | 0.02707 | 31 | 0.4688 |  | True | 208 | 52 |
| H4 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | E | - | 0.0009927 | 0.02707 | 31 | 0.971 |  | False | 208 | 52 |
| H7 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | TE | any | -0.01063 | 0.05414 | 31 | 0.8456 |  | None | 208 | 52 |
| H1 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | T | any | 0.004313 | 0.02661 | 31 | 0.8723 |  | None | 208 | 52 |
| H4 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | E | any | 0.02005 | 0.02661 | 31 | 0.4568 |  | None | 208 | 52 |
| H7 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | TE | any | 0.007014 | 0.05322 | 31 | 0.896 |  | None | 208 | 52 |

## Supply-line underweighting (Croson & Donohue sign test)

All conditions: 207 of 208 participants have alpha_N > alpha_I; two-sided sign test p = 1.02e-60. Per condition: see the underweighting columns of the cell means.

## Cell means

AC = 120 s + control video; AE = 120 s + education video; TC = 8 s + control video; TE = 8 s + education video

| condition | label | T | E | chains | participants_fitted | underweighting_n | underweighting_share | sign_test_p | alpha_N | alpha_I | alpha_N_tobit | alpha_I_tobit | total_cost | order_variance | bullwhip | zero_order_share | quiz_score_mean | recalled_seconds_correct_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AC | 120 s + control video | 0 | 0 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.147 | -0.2611 | -0.1622 | -0.285 | 1045 | 4.029 | 1.254 | 0.05128 | 2.462 | 1 |
| AE | 120 s + education video | 0 | 1 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.1407 | -0.2445 | -0.1509 | -0.2601 | 998.9 | 3.064 | 1.183 | 0.03125 | 3 | 1 |
| TC | 8 s + control video | 1 | 0 | 13 | 52 | 51 | 0.9808 | 2.354e-14 | -0.1218 | -0.2603 | -0.1532 | -0.3029 | 1130 | 4.862 | 1.31 | 0.05489 | 2.365 | 1 |
| TE | 8 s + education video | 1 | 1 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.1261 | -0.2367 | -0.1371 | -0.2532 | 1032 | 3.063 | 1.047 | 0.03646 | 2.942 | 1 |

## Replication across independent agent sets

Each H1-H7 estimate computed separately within each squad's blocks. The two squads of a condition were played by entirely separate agents.

| hypothesis | outcome | effect | squad A | squad B |
|---|---|---|---|---|
| H1 (supply line) | alpha_N | T | 0.02696 | 0.01156 |
| H4 (supply line) | alpha_N | E | 0.01931 | -0.02037 |
| H2 | total_cost | T | 59.54 | 58.62 |
| H3a | order_variance | T | 0.6552 | 0.136 |
| H3b | bullwhip | T | -0.006272 | -0.07856 |
| H5 | total_cost | E | -90.04 | -51.38 |
| H6a | order_variance | E | -1.02 | -1.804 |
| H6b | bullwhip | E | -0.08865 | -0.2591 |
| H7 (supply line) | alpha_N | TE | -0.08791 | 0.07952 |
| H7 (cost) | total_cost | TE | -83.64 | -16.92 |
| H1 (inventory) | alpha_I | T | 0.003666 | 0.005067 |
| H4 (inventory) | alpha_I | E | 0.03172 | 0.006439 |
| H7 (inventory) | alpha_I | TE | -0.02076 | 0.03942 |
## Additional analysis: effects within each group

Not one of the planned tests. Each row compares two conditions only (first minus second), e.g. the deadline effect among control-video teams. Same models as above, restricted to those two conditions; p-values are not adjusted for multiple comparisons.

| comparison | outcome | level | estimate | se | df | p | n_rows | p_agent_clustered | estimate_squad_A | estimate_squad_B |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 s + control video minus 120 s + control video | alpha_N | participant | 0.02517 | 0.01825 | 25 | 0.1801 | 104 | 0.5657 | 0.07092 | -0.02821 |
| 8 s + control video minus 120 s + control video | alpha_I | participant | 0.0008056 | 0.01517 | 25 | 0.9581 | 104 | 0.9828 | 0.01405 | -0.01464 |
| 8 s + control video minus 120 s + control video | total_cost | chain | 85.54 | 18.47 | 12 | 0.0005794 | 26 |  | 101.4 | 67.08 |
| 8 s + control video minus 120 s + control video | order_variance | chain | 0.8325 | 0.4547 | 12 | 0.09203 | 26 |  | 1.703 | -0.1826 |
| 8 s + control video minus 120 s + control video | bullwhip | chain | 0.05626 | 0.04935 | 12 | 0.2766 | 26 |  | 0.167 | -0.073 |
| 8 s + education video minus 120 s + education video | alpha_N | participant | 0.01454 | 0.01568 | 25 | 0.3628 | 104 | 0.6947 | -0.01699 | 0.05132 |
| 8 s + education video minus 120 s + education video | alpha_I | participant | 0.007819 | 0.01196 | 25 | 0.5192 | 104 | 0.8534 | -0.006716 | 0.02478 |
| 8 s + education video minus 120 s + education video | total_cost | chain | 32.69 | 15.18 | 12 | 0.05233 | 26 |  | 17.71 | 50.17 |
| 8 s + education video minus 120 s + education video | order_variance | chain | -0.001432 | 0.2065 | 12 | 0.9946 | 26 |  | -0.3922 | 0.4545 |
| 8 s + education video minus 120 s + education video | bullwhip | chain | -0.1355 | 0.03666 | 12 | 0.003054 | 26 |  | -0.1796 | -0.08412 |
| 120 s + education video minus 120 s + control video | alpha_N | participant | 0.006308 | 0.01854 | 25 | 0.7366 | 104 | 0.8945 | 0.06326 | -0.06014 |
| 120 s + education video minus 120 s + control video | alpha_I | participant | 0.01654 | 0.01323 | 25 | 0.2227 | 104 | 0.7404 | 0.0421 | -0.01327 |
| 120 s + education video minus 120 s + control video | total_cost | chain | -45.77 | 18.26 | 12 | 0.02755 | 26 |  | -48.21 | -42.92 |
| 120 s + education video minus 120 s + control video | order_variance | chain | -0.9649 | 0.4659 | 12 | 0.06056 | 26 |  | 0.02767 | -2.123 |
| 120 s + education video minus 120 s + control video | bullwhip | chain | -0.07143 | 0.06067 | 12 | 0.2619 | 26 |  | 0.08467 | -0.2535 |
| 8 s + education video minus 8 s + control video | alpha_N | participant | -0.004323 | 0.01361 | 25 | 0.7534 | 104 | 0.8941 | -0.02465 | 0.01939 |
| 8 s + education video minus 8 s + control video | alpha_I | participant | 0.02356 | 0.01302 | 25 | 0.08237 | 104 | 0.3888 | 0.02134 | 0.02615 |
| 8 s + education video minus 8 s + control video | total_cost | chain | -98.62 | 17.25 | 12 | 9.638e-05 | 26 |  | -131.9 | -59.83 |
| 8 s + education video minus 8 s + control video | order_variance | chain | -1.799 | 0.2856 | 12 | 3.961e-05 | 26 |  | -2.067 | -1.486 |
| 8 s + education video minus 8 s + control video | bullwhip | chain | -0.2632 | 0.03168 | 12 | 2.546e-06 | 26 |  | -0.262 | -0.2647 |
