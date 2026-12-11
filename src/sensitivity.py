"""Budget sensitivity analysis for wildfire mitigation."""

import numpy as np
import pandas as pd

from src.config import (
    BUDGETS,
    TAU,
    LAMBDA_PARAM,
    DEFAULT_SOLVER,
)

from src.optimization import solve_cvar_optimization


def run_budget_sensitivity(
    master_df,
    scenario_df,
    budgets=None,
    tau=TAU,
    lambda_param=LAMBDA_PARAM,
    solver=DEFAULT_SOLVER,
    equity_weighted=True,
):
    """Evaluate optimal mitigation across alternative budgets."""

    if budgets is None:
        budgets = BUDGETS

    budgets = sorted(set(float(b) for b in budgets))

    if not budgets or min(budgets) < 0:
        raise ValueError("Invalid budget grid.")

    records = []
    allocations = []

    for budget in budgets:

        results, _, summary = solve_cvar_optimization(
            master_df,
            scenario_df,
            budget=budget,
            tau=tau,
            lambda_param=lambda_param,
            solver=solver,
            equity_weighted=equity_weighted,
        )

        records.append(summary)

        allocation = results.copy()
        allocation["budget"] = budget
        allocations.append(allocation)

    sensitivity_df = pd.DataFrame(records)

    sensitivity_df["budget_billions"] = (
        sensitivity_df["budget"] / 1e9
    )

    sensitivity_df["mitigation_cost_billions"] = (
        sensitivity_df["mitigation_cost"] / 1e9
    )

    sensitivity_df["baseline_cvar_billions"] = (
        sensitivity_df["baseline_cvar"] / 1e9
    )

    sensitivity_df["optimized_cvar_billions"] = (
        sensitivity_df["optimized_cvar"] / 1e9
    )

    sensitivity_df["cvar_avoided"] = (
        sensitivity_df["baseline_cvar"]
        - sensitivity_df["optimized_cvar"]
    )

    # Incremental benefits between consecutive budgets
    sensitivity_df["incremental_budget"] = (
        sensitivity_df["budget"].diff()
    )

    sensitivity_df["incremental_spending"] = (
        sensitivity_df["mitigation_cost"].diff()
    )

    sensitivity_df["incremental_cvar_avoided"] = (
        -sensitivity_df["optimized_cvar"].diff()
    )

    spending_change = sensitivity_df[
        "incremental_spending"
    ].to_numpy()

    risk_change = sensitivity_df[
        "incremental_cvar_avoided"
    ].to_numpy()

    sensitivity_df["marginal_cvar_avoided_per_dollar"] = (
        np.divide(
            risk_change,
            spending_change,
            out=np.full(len(sensitivity_df), np.nan),
            where=spending_change > 1.0,
        )
    )

    allocation_df = pd.concat(
        allocations,
        ignore_index=True,
    )

    return sensitivity_df, allocation_df