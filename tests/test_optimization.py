"""Mathematical and numerical tests for CVaR optimization."""

import numpy as np

from src.optimization import (
    empirical_var,
    empirical_cvar,
    solve_cvar_optimization,
)


def test_empirical_var():
    losses = np.arange(1, 101)

    assert np.isclose(
        empirical_var(losses, 0.90),
        90,
    )


def test_empirical_cvar():
    losses = np.arange(1, 101)

    assert np.isclose(
        empirical_cvar(losses, 0.90),
        95.5,
    )


def test_fractional_tail_cvar():
    losses = np.array([1, 2, 3, 4, 5])

    expected = (5 + 0.5 * 4) / 1.5

    assert np.isclose(
        empirical_cvar(losses, 0.70),
        expected,
    )


def test_constant_loss_cvar():
    losses = np.full(100, 50.0)

    assert np.isclose(
        empirical_cvar(losses, 0.90),
        50.0,
    )


def test_optimal_status(baseline_solution):
    _, _, summary = baseline_solution

    assert summary["status"] == "optimal"


def test_budget_feasibility(baseline_solution):
    _, _, summary = baseline_solution

    assert summary["mitigation_cost"] <= 5e9 + 50


def test_allocation_bounds(baseline_solution):
    results, _, _ = baseline_solution

    assert results["x_opt"].between(0, 1).all()


def test_nonnegative_optimized_losses(baseline_solution):
    _, losses, _ = baseline_solution

    assert (losses["optimized_loss"] >= 0).all()


def test_mitigation_reduces_losses(baseline_solution):
    _, losses, _ = baseline_solution

    assert (
        losses["optimized_loss"]
        <= losses["baseline_loss"] + 1e-4
    ).all()


def test_cvar_reduction(baseline_solution):
    _, _, summary = baseline_solution

    assert (
        summary["optimized_cvar"]
        <= summary["baseline_cvar"]
    )


def test_solver_cvar_consistency(baseline_solution):
    _, _, summary = baseline_solution

    assert np.isclose(
        summary["solver_cvar"],
        summary["optimized_cvar"],
        rtol=1e-7,
        atol=1.0,
    )


def test_objective_consistency(baseline_solution):
    _, _, summary = baseline_solution

    expected = (
        summary["mitigation_cost"]
        + summary["lambda_param"]
        * summary["optimized_cvar"]
    )

    assert np.isclose(
        summary["objective_value"],
        expected,
        rtol=1e-7,
        atol=1.0,
    )


def test_baseline_cvar_regression(baseline_solution):
    _, _, summary = baseline_solution

    assert np.isclose(
        summary["baseline_cvar"],
        10.137309e9,
        rtol=1e-6,
    )


def test_optimized_cvar_regression(baseline_solution):
    _, _, summary = baseline_solution

    assert np.isclose(
        summary["optimized_cvar"],
        7.169079e9,
        rtol=1e-6,
    )


def test_risk_reduction_regression(baseline_solution):
    _, _, summary = baseline_solution

    assert np.isclose(
        summary["cvar_reduction_pct"],
        29.2803,
        atol=0.001,
    )


def test_zero_budget(simulation):
    master, scenarios, _ = simulation

    results, _, summary = solve_cvar_optimization(
        master,
        scenarios,
        budget=0,
    )

    assert np.allclose(
        results["x_opt"], 0, atol=1e-7
    )

    assert np.isclose(
        summary["baseline_cvar"],
        summary["optimized_cvar"],
        atol=1.0,
    )


def test_unweighted_optimization(simulation):
    master, scenarios, _ = simulation

    _, losses, summary = solve_cvar_optimization(
        master,
        scenarios,
        equity_weighted=False,
    )

    np.testing.assert_allclose(
        losses["baseline_loss"],
        losses["baseline_raw_loss"],
    )

    np.testing.assert_allclose(
        losses["optimized_loss"],
        losses["optimized_raw_loss"],
    )

    assert summary["equity_weighted"] is False