"""Sample size for the human Beer Game study. Run: python human_study/power.py

Hypotheses: human_study/HYPOTHESES.md. Results and reasoning: human_study/SAMPLE_SIZE.md.

Method: Hyndman & Embrey (2018), "Econometrics for Experiments", in The Handbook of Behavioral
Operations, Section 2.2.3. For a cluster design (List, Sadoff & Wagner 2011) the chapter gives
the participants needed per arm:

    n* = 2 (t_{alpha/2} + t_beta)^2 (sigma / delta)^2 (1 + (m - 1) rho)

sigma = person-level SD of the outcome, delta = effect to detect, m = people per cluster
(4 per chain), rho = correlation of outcomes within a chain (intracluster correlation).

Design: 2 x 2 between-chain factorial, T = tight vs adequate deadline, E = education vs control.
One block = one chain in each of the 4 cells = 16 people. K blocks give K chains per cell, N = 16K.

- A main effect (H1, H4) compares the 8K people in one arm with the 8K in the other: n* <= 8K.
- The interaction (H7) is a difference of differences of four cell means. Its variance is 4 times
  that of a main effect, so it needs 4 times the people for the same effect size: 4 n* <= 8K.
- Chain-level outcomes (costs, bullwhip; H2, H3, H5, H6) have one value per chain: m = 1, sigma is
  the between-chain SD, and an arm holds 2K chains.

t quantiles use the residual degrees of freedom of the chain-level model with block fixed effects:
4K chains - (K blocks + T + E + T x E) = 3K - 3. The handbook formula is checked against exact
noncentral-t power.
"""
from __future__ import annotations

import math

from scipy import stats

M = 4                                   # players per chain = cluster size
CELLS = 4                               # 2 x 2 design
CONTRAST_FACTOR = {"main": 1, "interaction": 4}   # Var(estimate) = factor x Var(main effect)

# Planning inputs for the supply-line weight alpha_N, Croson & Donohue (2006) (provenance in SAMPLE_SIZE.md)
EFFECT_N = 0.10
SD_N = 0.20
ICC_N = 0.20
POWER = 0.80
FAMILY_ALPHA = 0.05


def design_effect(icc: float, m: int = M) -> float:
    return 1 + (m - 1) * icc


def residual_df(k: int) -> int:
    return 3 * k - 3


def quantile_sum(alpha: float, power: float, df: int | None = None) -> float:
    """t_{alpha/2} + t_beta (two-sided test). df=None gives the large-sample (normal) value."""
    if df is None:
        return stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)
    return stats.t.ppf(1 - alpha / 2, df) + stats.t.ppf(power, df)


def handbook_n_per_arm(sd: float, effect: float, icc: float, m: int = M, alpha: float = 0.05,
                       power: float = POWER, df: int | None = None) -> float:
    """n* = 2 (t_{alpha/2} + t_beta)^2 (sigma/delta)^2 (1 + (m-1) rho): people per arm."""
    return 2 * quantile_sum(alpha, power, df) ** 2 * (sd / effect) ** 2 * design_effect(icc, m)


def chains_per_cell(sd: float, effect: float, icc: float = 0.0, m: int = M, alpha: float = 0.05,
                    power: float = POWER, contrast: str = "main") -> int:
    """Smallest K (chains per cell) meeting the handbook formula with t quantiles at df = 3K - 3."""
    factor = CONTRAST_FACTOR[contrast]
    for k in range(2, 1_000_000):
        arm_size = (CELLS // 2) * k * m          # people (or chains, if m = 1) in one arm
        if arm_size >= factor * handbook_n_per_arm(sd, effect, icc, m, alpha, power, residual_df(k)):
            return k
    raise ValueError("no sample size found")


def exact_power(k: int, sd: float, effect: float, icc: float = 0.0, m: int = M,
                alpha: float = 0.05, contrast: str = "main") -> float:
    """Two-sided power from the noncentral t distribution, for checking the handbook formula."""
    se = math.sqrt(CONTRAST_FACTOR[contrast] * sd ** 2 * design_effect(icc, m) / m / k)
    df, nc = residual_df(k), abs(effect) / se
    crit = stats.t.ppf(1 - alpha / 2, df)
    return stats.nct.sf(crit, df, nc) + stats.nct.cdf(-crit, df, nc)


def min_detectable_effect(k: int, sd: float = 1.0, icc: float = 0.0, m: int = 1, alpha: float = 0.05,
                          power: float = POWER, contrast: str = "main") -> float:
    """Smallest effect with the target power at K chains per cell (sd=1, m=1: chain-level SD units)."""
    se = math.sqrt(CONTRAST_FACTOR[contrast] * sd ** 2 * design_effect(icc, m) / m / k)
    return quantile_sum(alpha, power, residual_df(k)) * se


def round_up_to_blocks(people: float) -> int:
    return M * CELLS * math.ceil(people / (M * CELLS))


# ------------------------------------------------------------------ report ----

N_SCENARIOS = [
    # label, contrast, effect, alpha per test
    ("H1 alone (tight - adequate)", "main", EFFECT_N, FAMILY_ALPHA),
    ("H1 + H4, Bonferroni .05/2 (recommended)", "main", EFFECT_N, FAMILY_ALPHA / 2),
    ("H1 + H4 + H7 on alpha_N, .05/3: H1 or H4", "main", EFFECT_N, FAMILY_ALPHA / 3),
    ("H1 + H4 + H7 on alpha_N, .05/3: H7, delta_TE = 0.20", "interaction", 0.20, FAMILY_ALPHA / 3),
    ("H1 + H4 + H7 on alpha_N, .05/3: H7, delta_TE = 0.10", "interaction", 0.10, FAMILY_ALPHA / 3),
]


def n_row(contrast, effect, alpha, sd=SD_N, icc=ICC_N):
    k = chains_per_cell(sd, effect, icc, alpha=alpha, contrast=contrast)
    large_sample = 2 * CONTRAST_FACTOR[contrast] * handbook_n_per_arm(sd, effect, icc, alpha=alpha)
    return k, large_sample, exact_power(k, sd, effect, icc, alpha=alpha, contrast=contrast)


def main():
    print(f"Inputs for the supply-line weight alpha_N: delta = {EFFECT_N}, sigma = {SD_N}, rho = {ICC_N}, m = {M}, power = {POWER:.0%}, "
          f"two-sided tests. Design effect 1 + (m-1) rho = {design_effect(ICC_N):.2f}")

    alpha = FAMILY_ALPHA / 2
    q = quantile_sum(alpha, POWER)
    n_star = handbook_n_per_arm(SD_N, EFFECT_N, ICC_N, alpha=alpha)
    print(f"\nWorked example, H1 at alpha = {alpha} (large-sample quantiles):")
    print(f"  n* = 2 x ({stats.norm.ppf(1 - alpha / 2):.4f} + {stats.norm.ppf(POWER):.4f})^2 x "
          f"({SD_N}/{EFFECT_N})^2 x {design_effect(ICC_N):.2f} = 2 x {q ** 2:.4f} x {(SD_N / EFFECT_N) ** 2:.0f}"
          f" x {design_effect(ICC_N):.2f} = {n_star:.1f} people per arm")
    print(f"  two arms -> {2 * n_star:.1f} people -> whole blocks of 16: {round_up_to_blocks(2 * n_star)}")
    k = chains_per_cell(SD_N, EFFECT_N, ICC_N, alpha=alpha)
    print(f"  with t quantiles at df = 3K - 3: K = {k} chains per cell, df = {residual_df(k)}, "
          f"N = {16 * k} people ({4 * k} chains)")

    print("\nTable 1. Supply-line weight alpha_N (participant level, clustered in chains)")
    print(f"{'scenario':48s} {'alpha':>7s} {'z-formula N':>11s} {'K/cell':>7s} {'chains':>7s} "
          f"{'people':>7s} {'exact power':>11s}")
    for label, contrast, effect, a in N_SCENARIOS:
        k, large, pw = n_row(contrast, effect, a)
        print(f"{label:48s} {a:7.4f} {large:11.0f} {k:7d} {4 * k:7d} {16 * k:7d} {pw:11.3f}")
    k = chains_per_cell(SD_N, EFFECT_N, ICC_N, alpha=alpha)
    print(f"With K = {k}, smallest H7 interaction on alpha_N with 80% power: "
          + ", ".join(f"{min_detectable_effect(k, SD_N, ICC_N, M, a, contrast='interaction'):.3f} at alpha {a}"
                      for a in (0.05, 0.025)))

    print("\nTable 2. People needed for H1 + H4 (alpha .025 each), by person SD (rows) and within-chain rho")
    iccs = [0.0, 0.1, 0.2, 0.3]
    print(f"{'SD':>6s}" + "".join(f"{'rho=' + format(r, '.1f'):>10s}" for r in iccs))
    for sd in [0.100, 0.141, 0.193, 0.20, 0.30, 0.40]:
        cells = [16 * chains_per_cell(sd, EFFECT_N, r, alpha=alpha) for r in iccs]
        print(f"{sd:6.3f}" + "".join(f"{c:10d}" for c in cells))

    print(f"\nTable 3. People needed for H1 + H4 (alpha .025 each, SD {SD_N}, rho {ICC_N}), by effect delta")
    for effect in [0.025, 0.05, 0.075, 0.10, 0.15]:
        print(f"  delta = {effect:5.3f}: {16 * chains_per_cell(SD_N, effect, ICC_N, alpha=alpha):6d} people")

    k = chains_per_cell(SD_N, EFFECT_N, ICC_N, alpha=alpha)
    print(f"\nTable 4. Chain-level outcomes (H2, H3, H5, H6, H7 on cost) with K = {k} chains per cell: "
          "minimum detectable effect in between-chain SD units (80% power)")
    alphas = [(".05", 0.05), (".025", 0.025), (".05/6", 0.05 / 6)]
    print(f"{'contrast':14s}" + "".join(f"{'alpha ' + name:>14s}" for name, _ in alphas))
    for contrast in ["main", "interaction"]:
        print(f"{contrast:14s}" + "".join(f"{min_detectable_effect(k, alpha=a, contrast=contrast):14.3f}"
                                          for _, a in alphas))

    print("\nRecruitment: people above are completed participants. With independent in-game dropout "
          "probability p, a 4-person chain survives with probability (1-p)^4:")
    for p in [0.02, 0.05, 0.10]:
        print(f"  p = {p:.2f}: assign {round_up_to_blocks(16 * k / (1 - p) ** 4)} people "
              f"to expect {16 * k} completed")


if __name__ == "__main__":
    main()
