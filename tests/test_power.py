"""Checks for the human-study sample-size calculation (human_study/power.py)."""
import pytest

from human_study import power


def test_handbook_formula_matches_hand_calculation():
    # 2 (1.95996 + 0.84162)^2 (0.40/0.30)^2 (1 + 3 x 0.20) = 44.65 people per arm (old Experiment 16 check)
    assert power.handbook_n_per_arm(0.40, 0.30, 0.20) == pytest.approx(44.6514, abs=1e-3)
    assert power.design_effect(0.20) == pytest.approx(1.6)


def test_g_sample_sizes_reproduce_old_independent_calculation():
    # Old repo Experiment 15/16 (noncentral t, additive model): 51 and 62 chains per cell
    assert power.chains_per_cell(0.40, 0.10, 0.20, alpha=0.05) == 51
    assert power.chains_per_cell(0.40, 0.10, 0.20, alpha=0.025) == 62
    # SD sensitivity at alpha .05: 96, 176, 704 people
    assert [16 * power.chains_per_cell(sd, 0.10, 0.20) for sd in (0.124, 0.176, 0.37)] == [96, 176, 704]


@pytest.mark.parametrize("contrast,effect,alpha", [("main", 0.10, 0.05), ("main", 0.10, 0.025),
                                                    ("interaction", 0.20, 0.05 / 3)])
def test_chosen_k_is_smallest_with_80_percent_exact_power(contrast, effect, alpha):
    k = power.chains_per_cell(0.40, effect, 0.20, alpha=alpha, contrast=contrast)
    assert power.exact_power(k, 0.40, effect, 0.20, alpha=alpha, contrast=contrast) >= 0.80
    assert power.exact_power(k - 1, 0.40, effect, 0.20, alpha=alpha, contrast=contrast) < 0.80


def test_interaction_needs_four_times_the_sample_of_a_main_effect():
    main = power.chains_per_cell(0.40, 0.10, 0.20, alpha=0.05)
    interaction = power.chains_per_cell(0.40, 0.10, 0.20, alpha=0.05, contrast="interaction")
    assert interaction / main == pytest.approx(4, rel=0.03)
    assert power.chains_per_cell(0.40, 0.20, 0.20, alpha=0.05, contrast="interaction") == main


def test_min_detectable_effect_inverts_sample_size():
    k = 62
    d = power.min_detectable_effect(k, alpha=0.025)
    assert power.chains_per_cell(1.0, d * 1.0001, m=1, alpha=0.025) == k
    assert power.exact_power(k, 1.0, d, m=1, alpha=0.025) == pytest.approx(0.80, abs=0.01)


def test_planning_inputs_for_supply_line_weight():
    # SAMPLE_SIZE.md: delta .10, sigma .20 (Croson & Donohue 2006 Appendix 1 SD .193, rounded up), rho .20
    assert (power.EFFECT_N, power.SD_N, power.ICC_N) == (0.10, 0.20, 0.20)
    assert power.chains_per_cell(power.SD_N, power.EFFECT_N, power.ICC_N, alpha=0.025) == 17  # 272 people
    assert power.chains_per_cell(power.SD_N, 0.05, power.ICC_N, alpha=0.025) == 62           # 992 people
