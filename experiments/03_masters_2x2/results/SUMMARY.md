# Results: 2 x 2 simulated master's students: decision time x education video (H1-H7)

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
| total_cost | 1093 | 1056 | 1169 | 1031 |
| holding_cost | 1084 | 1053 | 1159 | 1026 |
| backlog_cost | 8.846 | 2.615 | 10.23 | 5.231 |
| order_variance | 4.243 | 2.849 | 5.019 | 3.346 |
| bullwhip | 1.278 | 1.252 | 1.389 | 1.176 |
| bullwhip_vs_demand | 0.631 | 0.4256 | 0.7504 | 0.4975 |
| zero_order_share | 0.05248 | 0.03245 | 0.0641 | 0.04768 |
| alpha_N | -0.153 | -0.09783 | -0.09139 | -0.1456 |
| alpha_I | -0.2812 | -0.2364 | -0.2474 | -0.2482 |
| underweighting_share | 1 | 1 | 1 | 0.9615 |
| alpha_N_tobit | -0.1703 | -0.1138 | -0.1263 | -0.173 |
| alpha_I_tobit | -0.3053 | -0.2592 | -0.2959 | -0.285 |

## Definitions

See the docstring at the top of `beergame/analysis.py`.
## Hypothesis tests (2 x 2)

> AI role-play by the configured model, not human data.

Effects (two-sided tests): **T** = tight - adequate time (averaged over videos); **E** = education - control video (averaged over decision times); **TE** = education effect at tight time - education effect at adequate time.
Pipeline underweighting follows Croson & Donohue (2006): alpha_N = supply-line weight, alpha_I = inventory weight from each participant's Eq. 6 regression; underweighting means alpha_N > alpha_I. Participant-level weights: chain-clustered standard errors, t on chains - 1 df. Chain-level outcomes: OLS with block fixed effects. p_holm is Holm-adjusted within the primary, secondary, moderation and inventory-weight families; sensitivity and robustness rows are not adjusted.

| hypothesis | family | outcome | level | effect | predicted_sign | estimate | se | df | p | p_holm | direction_as_predicted | n_rows | n_chains |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 (supply line) | primary | alpha_N | participant | T | + | 0.006883 | 0.01344 | 51 | 0.6108 | 1 | True | 208 | 52 |
| H4 (supply line) | primary | alpha_N | participant | E | - | 0.0004392 | 0.01344 | 51 | 0.9741 | 1 | False | 208 | 52 |
| H2 | secondary | total_cost | chain | T | + | 25.54 | 13.46 | 36 | 0.06585 | 0.1317 | True | 52 | 52 |
| H3a | secondary | order_variance | chain | T | + | 0.6366 | 0.2156 | 36 | 0.005518 | 0.01655 | True | 52 | 52 |
| H3b | secondary | bullwhip | chain | T | + | 0.01775 | 0.02626 | 36 | 0.5033 | 0.5033 | True | 52 | 52 |
| H5 | secondary | total_cost | chain | E | - | -87.54 | 13.46 | 36 | 1.487e-07 | 7.435e-07 | True | 52 | 52 |
| H6a | secondary | order_variance | chain | E | - | -1.534 | 0.2156 | 36 | 2.335e-08 | 1.401e-07 | True | 52 | 52 |
| H6b | secondary | bullwhip | chain | E | - | -0.1194 | 0.02626 | 36 | 5.945e-05 | 0.0002378 | True | 52 | 52 |
| H7 (supply line) | moderation | alpha_N | participant | TE | any | -0.1094 | 0.02688 | 51 | 0.0001643 | 0.0003287 | None | 208 | 52 |
| H7 (cost) | moderation | total_cost | chain | TE | any | -100.8 | 26.92 | 36 | 0.0006338 | 0.0006338 | None | 52 | 52 |
| H1 (inventory) | inventory weight | alpha_I | participant | T | any | 0.01101 | 0.01193 | 51 | 0.3605 | 0.3605 | None | 208 | 52 |
| H4 (inventory) | inventory weight | alpha_I | participant | E | any | 0.02197 | 0.01193 | 51 | 0.07138 | 0.1844 | None | 208 | 52 |
| H7 (inventory) | inventory weight | alpha_I | participant | TE | any | -0.04564 | 0.02386 | 51 | 0.06146 | 0.1844 | None | 208 | 52 |
| H1 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | T | + | -0.007618 | 0.0134 | 51 | 0.5721 |  | False | 208 | 52 |
| H4 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | E | - | 0.004903 | 0.0134 | 51 | 0.7159 |  | False | 208 | 52 |
| H7 (supply line) Tobit | sensitivity | alpha_N_tobit | participant | TE | any | -0.1031 | 0.02679 | 51 | 0.0003325 |  | None | 208 | 52 |
| H1 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | T | any | -0.008189 | 0.01243 | 51 | 0.5129 |  | None | 208 | 52 |
| H4 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | E | any | 0.02851 | 0.01243 | 51 | 0.0259 |  | None | 208 | 52 |
| H7 (inventory) Tobit | sensitivity | alpha_I_tobit | participant | TE | any | -0.03523 | 0.02485 | 51 | 0.1624 |  | None | 208 | 52 |
| H1 (supply line) chain means | robustness | alpha_N | chain | T | + | 0.006883 | 0.01541 | 36 | 0.6577 |  | True | 52 | 52 |
| H4 (supply line) chain means | robustness | alpha_N | chain | E | - | 0.0004392 | 0.01541 | 36 | 0.9774 |  | False | 52 | 52 |
| H7 (supply line) chain means | robustness | alpha_N | chain | TE | any | -0.1094 | 0.03081 | 36 | 0.001096 |  | None | 52 | 52 |
| H1 (inventory) chain means | robustness | alpha_I | chain | T | any | 0.01101 | 0.01368 | 36 | 0.4261 |  | None | 52 | 52 |
| H4 (inventory) chain means | robustness | alpha_I | chain | E | any | 0.02197 | 0.01368 | 36 | 0.1169 |  | None | 52 | 52 |
| H7 (inventory) chain means | robustness | alpha_I | chain | TE | any | -0.04564 | 0.02736 | 36 | 0.1039 |  | None | 52 | 52 |
| H1 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | T | + | 0.006883 | 0.02569 | 31 | 0.7906 |  | True | 208 | 52 |
| H4 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | E | - | 0.0004392 | 0.02569 | 31 | 0.9865 |  | False | 208 | 52 |
| H7 (supply line) agent-clustered | robustness | alpha_N | participant_by_agent | TE | any | -0.1094 | 0.05139 | 31 | 0.04137 |  | None | 208 | 52 |
| H1 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | T | any | 0.01101 | 0.02839 | 31 | 0.7008 |  | None | 208 | 52 |
| H4 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | E | any | 0.02197 | 0.02839 | 31 | 0.4448 |  | None | 208 | 52 |
| H7 (inventory) agent-clustered | robustness | alpha_I | participant_by_agent | TE | any | -0.04564 | 0.05677 | 31 | 0.4276 |  | None | 208 | 52 |

## Supply-line underweighting (Croson & Donohue sign test)

All conditions: 206 of 208 participants have alpha_N > alpha_I; two-sided sign test p = 1.06e-58. Per condition: see the underweighting columns of the cell means.

## Cell means

AC = 120 s + control video; AE = 120 s + education video; TC = 8 s + control video; TE = 8 s + education video

| condition | label | T | E | chains | participants_fitted | underweighting_n | underweighting_share | sign_test_p | alpha_N | alpha_I | alpha_N_tobit | alpha_I_tobit | total_cost | order_variance | bullwhip | zero_order_share | quiz_score_mean | recalled_seconds_correct_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AC | 120 s + control video | 0 | 0 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.153 | -0.2812 | -0.1703 | -0.3053 | 1093 | 4.243 | 1.278 | 0.05248 | 2.25 | 1 |
| AE | 120 s + education video | 0 | 1 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.09783 | -0.2364 | -0.1138 | -0.2592 | 1056 | 2.849 | 1.252 | 0.03245 | 2.962 | 1 |
| TC | 8 s + control video | 1 | 0 | 13 | 52 | 52 | 1 | 4.441e-16 | -0.09139 | -0.2474 | -0.1263 | -0.2959 | 1169 | 5.019 | 1.389 | 0.0641 | 2.25 | 1 |
| TE | 8 s + education video | 1 | 1 | 13 | 52 | 50 | 0.9615 | 6.124e-13 | -0.1456 | -0.2482 | -0.173 | -0.285 | 1031 | 3.346 | 1.176 | 0.04768 | 2.962 | 1 |

## Replication across independent agent sets

Each H1-H7 estimate computed separately within each squad's blocks. The two squads of a condition were played by entirely separate agents.

| hypothesis | outcome | effect | squad A | squad B |
|---|---|---|---|---|
| H1 (supply line) | alpha_N | T | 0.03007 | -0.02016 |
| H4 (supply line) | alpha_N | E | -0.02833 | 0.03401 |
| H2 | total_cost | T | 19.29 | 32.83 |
| H3a | order_variance | T | 0.2243 | 1.118 |
| H3b | bullwhip | T | 0.04221 | -0.01078 |
| H5 | total_cost | E | -95.5 | -78.25 |
| H6a | order_variance | E | -1.637 | -1.413 |
| H6b | bullwhip | E | -0.1455 | -0.08893 |
| H7 (supply line) | alpha_N | TE | -0.07936 | -0.1444 |
| H7 (cost) | total_cost | TE | -209.9 | 26.5 |
| H1 (inventory) | alpha_I | T | 0.03645 | -0.01868 |
| H4 (inventory) | alpha_I | E | 0.00156 | 0.04579 |
| H7 (inventory) | alpha_I | TE | -0.005142 | -0.09288 |
## Additional analysis: effects within each group

Not one of the planned tests. Each row compares two conditions only (first minus second), e.g. the deadline effect among control-video teams. Same models as above, restricted to those two conditions; p-values are not adjusted for multiple comparisons.

| comparison | outcome | level | estimate | se | df | p | n_rows | p_agent_clustered | estimate_squad_A | estimate_squad_B |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 s + control video minus 120 s + control video | alpha_N | participant | 0.06157 | 0.01282 | 25 | 6.213e-05 | 104 | 0.1237 | 0.06974 | 0.05203 |
| 8 s + control video minus 120 s + control video | alpha_I | participant | 0.03383 | 0.01026 | 25 | 0.002922 | 104 | 0.4613 | 0.03903 | 0.02776 |
| 8 s + control video minus 120 s + control video | total_cost | chain | 75.92 | 19.45 | 12 | 0.002101 | 26 |  | 124.2 | 19.58 |
| 8 s + control video minus 120 s + control video | order_variance | chain | 0.7761 | 0.1927 | 12 | 0.001679 | 26 |  | 0.8706 | 0.6658 |
| 8 s + control video minus 120 s + control video | bullwhip | chain | 0.1109 | 0.03713 | 12 | 0.01136 | 26 |  | 0.1731 | 0.03827 |
| 8 s + education video minus 120 s + education video | alpha_N | participant | -0.0478 | 0.0177 | 25 | 0.01223 | 104 | 0.2089 | -0.009614 | -0.09235 |
| 8 s + education video minus 120 s + education video | alpha_I | participant | -0.01181 | 0.01672 | 25 | 0.4865 | 104 | 0.7616 | 0.03388 | -0.06512 |
| 8 s + education video minus 120 s + education video | total_cost | chain | -24.85 | 21.27 | 12 | 0.2655 | 26 |  | -85.64 | 46.08 |
| 8 s + education video minus 120 s + education video | order_variance | chain | 0.4972 | 0.4299 | 12 | 0.27 | 26 |  | -0.422 | 1.57 |
| 8 s + education video minus 120 s + education video | bullwhip | chain | -0.07536 | 0.04097 | 12 | 0.0907 | 26 |  | -0.08865 | -0.05984 |
| 120 s + education video minus 120 s + control video | alpha_N | participant | 0.05512 | 0.01614 | 25 | 0.002186 | 104 | 0.07068 | 0.01135 | 0.1062 |
| 120 s + education video minus 120 s + control video | alpha_I | participant | 0.04479 | 0.01477 | 25 | 0.005574 | 104 | 0.2315 | 0.004131 | 0.09223 |
| 120 s + education video minus 120 s + control video | total_cost | chain | -37.15 | 18.43 | 12 | 0.06672 | 26 |  | 9.429 | -91.5 |
| 120 s + education video minus 120 s + control video | order_variance | chain | -1.394 | 0.3008 | 12 | 0.0005758 | 26 |  | -0.9903 | -1.865 |
| 120 s + education video minus 120 s + control video | bullwhip | chain | -0.0263 | 0.0407 | 12 | 0.5303 | 26 |  | -0.01465 | -0.03988 |
| 8 s + education video minus 8 s + control video | alpha_N | participant | -0.05425 | 0.01818 | 25 | 0.006277 | 104 | 0.2438 | -0.06801 | -0.03818 |
| 8 s + education video minus 8 s + control video | alpha_I | participant | -0.0008462 | 0.01559 | 25 | 0.9572 | 104 | 0.9856 | -0.001011 | -0.0006537 |
| 8 s + education video minus 8 s + control video | total_cost | chain | -137.9 | 24.58 | 12 | 0.0001141 | 26 |  | -200.4 | -65 |
| 8 s + education video minus 8 s + control video | order_variance | chain | -1.673 | 0.3368 | 12 | 0.0003269 | 26 |  | -2.283 | -0.9615 |
| 8 s + education video minus 8 s + control video | bullwhip | chain | -0.2125 | 0.03948 | 12 | 0.0001645 | 26 |  | -0.2764 | -0.138 |
