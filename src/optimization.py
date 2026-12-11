"""Equity-weighted CVaR optimization for wildfire mitigation."""

import cvxpy as cp
import numpy as np
import pandas as pd

from src.config import (
    BASELINE_BUDGET,
    TAU,
    LAMBDA_PARAM,
    DEFAULT_SOLVER,
)


# Express monetary quantities in billions during optimization.
MONEY_SCALE = 1e9


def empirical_var(losses, tau=TAU):
    """Calculate empirical Value-at-Risk."""
    losses = np.asarray(losses, dtype=float)

    if losses.size == 0:
        raise ValueError("Loss distribution is empty.")

    if not 0 < tau < 1:
        raise ValueError("Confidence level must lie in (0, 1).")

    return float(
        np.quantile(losses, tau, method="inverted_cdf")
    )


def empirical_cvar(losses, tau=TAU):
    """Calculate empirical CVaR with fractional tail weighting."""
    losses = np.asarray(losses, dtype=float)

    eta = empirical_var(losses, tau)

    return float(
        eta + np.maximum(losses - eta, 0).mean() / (1 - tau)
    )


def build_loss_matrix(
    master_df: pd.DataFrame,
    scenario_df: pd.DataFrame,
    equity_weighted: bool = True,
):
    """Construct county-by-scenario baseline loss matrix."""

    counties = master_df["county"].tolist()
    scenarios = sorted(scenario_df["scenario"].unique())

    if scenario_df.duplicated(["county", "scenario"]).any():
        raise ValueError("Duplicate county-scenario observations.")

    loss_table = scenario_df.pivot(
        index="county",
        columns="scenario",
        values="raw_loss",
    )

    loss_table = loss_table.reindex(
        index=counties,
        columns=scenarios,
    )

    A = loss_table.to_numpy(dtype=float)

    if not np.isfinite(A).all():
        raise ValueError("Missing or invalid scenario losses.")

    if (A < 0).any():
        raise ValueError("Scenario losses must be non-negative.")

    if equity_weighted:
        weights = master_df["equity_weight"].to_numpy(dtype=float)
    else:
        weights = np.ones(len(counties))

    A_weighted = weights[:, None] * A

    return A, A_weighted, scenarios


def solve_cvar_optimization(
    master_df: pd.DataFrame,
    scenario_df: pd.DataFrame,
    budget: float = BASELINE_BUDGET,
    tau: float = TAU,
    lambda_param: float = LAMBDA_PARAM,
    solver: str = DEFAULT_SOLVER,
    equity_weighted: bool = True,
):
    """Solve the wildfire mitigation allocation problem."""

    if budget < 0:
        raise ValueError("Budget must be non-negative.")

    if not 0 < tau < 1:
        raise ValueError("Confidence level must lie in (0, 1).")

    if lambda_param <= 0:
        raise ValueError("Risk coefficient must be positive.")

    if solver not in cp.installed_solvers():
        raise ValueError(f"Solver {solver} is not installed.")

    A, A_weighted, scenarios = build_loss_matrix(
        master_df,
        scenario_df,
        equity_weighted=equity_weighted,
    )

    n_counties, n_scenarios = A_weighted.shape

    gamma = master_df["gamma_i"].to_numpy(dtype=float)

    high_risk_houses = master_df["H_hr_i"].to_numpy(dtype=float)

    cost_per_structure = master_df["c_i"].to_numpy(dtype=float)

    full_mitigation_cost = (
        cost_per_structure * high_risk_houses
    )

    # Numerical scaling
    A_scaled = A_weighted / MONEY_SCALE
    cost_scaled = full_mitigation_cost / MONEY_SCALE
    budget_scaled = budget / MONEY_SCALE

    # Decision variables
    x = cp.Variable(n_counties, nonneg=True)
    eta = cp.Variable()
    xi = cp.Variable(n_scenarios, nonneg=True)

    # Scenario losses after mitigation
    remaining_exposure = 1 - cp.multiply(gamma, x)

    scenario_losses = A_scaled.T @ remaining_exposure

    mitigation_cost = cost_scaled @ x

    cvar = eta + cp.sum(xi) / (
        (1 - tau) * n_scenarios
    )

    objective = cp.Minimize(
        mitigation_cost + lambda_param * cvar
    )

    constraints = [
        x <= 1,
        mitigation_cost <= budget_scaled,
        xi >= scenario_losses - eta,
    ]

    problem = cp.Problem(objective, constraints)

    problem.solve(solver=solver)

    if problem.status not in (
        cp.OPTIMAL,
        cp.OPTIMAL_INACCURATE,
    ):
        raise RuntimeError(
            f"Optimization failed: {problem.status}"
        )

    if x.value is None:
        raise RuntimeError("Solver returned no allocation.")

    x_raw = np.asarray(x.value).reshape(-1)

    if (x_raw < -1e-7).any() or (x_raw > 1 + 1e-7).any():
        raise RuntimeError("Invalid mitigation allocation.")

    # Remove negligible solver tolerance violations.
    x_opt = np.clip(x_raw, 0, 1)

    spending = full_mitigation_cost * x_opt
    total_spending = float(spending.sum())

    budget_tolerance = max(1.0, budget * 1e-8)

    if total_spending > budget + budget_tolerance:
        raise RuntimeError("Mitigation budget exceeded.")

    # Equity-weighted scenario losses
    baseline_losses = A_weighted.sum(axis=0)

    optimized_losses = (
        A_weighted.T @ (1 - gamma * x_opt)
    )

    # Unweighted economic losses
    baseline_raw_losses = A.sum(axis=0)

    optimized_raw_losses = (
        A.T @ (1 - gamma * x_opt)
    )

    baseline_cvar = empirical_cvar(baseline_losses, tau)
    optimized_cvar = empirical_cvar(optimized_losses, tau)

    baseline_var = empirical_var(baseline_losses, tau)
    optimized_var = empirical_var(optimized_losses, tau)

    loss_reduction = baseline_losses - optimized_losses

    reduction_pct = np.divide(
        100 * loss_reduction,
        baseline_losses,
        out=np.zeros_like(loss_reduction),
        where=baseline_losses > 0,
    )

    cvar_reduction_pct = (
        100 * (baseline_cvar - optimized_cvar) / baseline_cvar
        if baseline_cvar > 0 else 0.0
    )

    # County-level mitigation allocation
    results_df = pd.DataFrame({
        "county": master_df["county"].to_numpy(),
        "I_i": master_df["I_i"].to_numpy(),
        "equity_weight": master_df["equity_weight"].to_numpy(),
        "x_opt": x_opt,
        "mitigation_share_pct": 100 * x_opt,
        "cost_per_structure": cost_per_structure,
        "high_risk_houses": high_risk_houses,
        "mitigation_spending": spending,
        "gamma_i": gamma,
    })

    results_df = results_df.sort_values(
        "mitigation_spending",
        ascending=False,
    ).reset_index(drop=True)

    # Scenario-level results
    scenario_results_df = pd.DataFrame({
        "scenario": scenarios,
        "baseline_loss": baseline_losses,
        "optimized_loss": optimized_losses,
        "loss_reduction": loss_reduction,
        "loss_reduction_pct": reduction_pct,
        "baseline_raw_loss": baseline_raw_losses,
        "optimized_raw_loss": optimized_raw_losses,
    })

    summary = {
        "status": problem.status,
        "solver": solver,
        "budget": float(budget),
        "tau": float(tau),
        "lambda_param": float(lambda_param),
        "equity_weighted": equity_weighted,
        "objective_value": float(problem.value * MONEY_SCALE),
        "mitigation_cost": total_spending,
        "budget_utilization_pct": (
            100 * total_spending / budget if budget > 0 else 0.0
        ),
        "eta": float(eta.value * MONEY_SCALE),
        "solver_cvar": float(cvar.value * MONEY_SCALE),
        "baseline_var": baseline_var,
        "optimized_var": optimized_var,
        "baseline_cvar": baseline_cvar,
        "optimized_cvar": optimized_cvar,
        "cvar_reduction_pct": cvar_reduction_pct,
        "baseline_mean_loss": float(baseline_losses.mean()),
        "optimized_mean_loss": float(optimized_losses.mean()),
        "baseline_max_loss": float(baseline_losses.max()),
        "optimized_max_loss": float(optimized_losses.max()),
        "baseline_raw_cvar": empirical_cvar(
            baseline_raw_losses, tau
        ),
        "optimized_raw_cvar": empirical_cvar(
            optimized_raw_losses, tau
        ),
        "fully_mitigated_counties": int(
            np.sum(x_opt >= 1 - 1e-6)
        ),
        "partially_mitigated_counties": int(
            np.sum((x_opt > 1e-6) & (x_opt < 1 - 1e-6))
        ),
        "unmitigated_counties": int(
            np.sum(x_opt <= 1e-6)
        ),
    }

    return results_df, scenario_results_df, summary
