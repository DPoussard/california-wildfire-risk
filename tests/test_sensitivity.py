"""Tests for mitigation budget sensitivity analysis."""

import numpy as np


def test_budget_grid(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    np.testing.assert_allclose(
        sensitivity["budget_billions"],
        [0, 1, 2.5, 5, 7.5, 10],
    )


def test_all_problems_solved(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    assert (
        sensitivity["status"] == "optimal"
    ).all()


def test_budget_feasibility(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    assert (
        sensitivity["mitigation_cost"]
        <= sensitivity["budget"] + 100
    ).all()


def test_common_baseline(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    assert np.allclose(
        sensitivity["baseline_cvar"],
        sensitivity["baseline_cvar"].iloc[0],
    )


def test_zero_budget_no_reduction(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    zero = sensitivity.iloc[0]

    assert np.isclose(
        zero["mitigation_cost"], 0, atol=1
    )

    assert np.isclose(
        zero["baseline_cvar"],
        zero["optimized_cvar"],
        atol=1,
    )


def test_objective_monotonicity(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    assert (
        np.diff(sensitivity["objective_value"]) <= 100
    ).all()


def test_cvar_monotonicity(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    assert (
        np.diff(sensitivity["optimized_cvar"]) <= 100
    ).all()


def test_theoretical_reduction_bound(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    assert sensitivity["cvar_reduction_pct"].between(
        -1e-6,
        40 + 1e-6,
    ).all()


def test_diminishing_marginal_benefits(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    marginal = sensitivity[
        "marginal_cvar_avoided_per_dollar"
    ].dropna().to_numpy()

    assert (marginal >= 0).all()

    assert (np.diff(marginal) <= 1e-6).all()


def test_nonbinding_high_budget(sensitivity_solution):
    sensitivity, _ = sensitivity_solution

    highest = sensitivity.iloc[-1]

    assert highest["mitigation_cost"] < highest["budget"]

    assert np.isclose(
        highest["mitigation_cost_billions"],
        8.2708,
        atol=0.001,
    )


def test_allocation_coverage(sensitivity_solution):
    sensitivity, allocations = sensitivity_solution

    assert len(allocations) == 58 * len(sensitivity)

    assert not allocations.duplicated(
        ["budget", "county"]
    ).any()