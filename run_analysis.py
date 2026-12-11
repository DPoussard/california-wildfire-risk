"""Run the complete California wildfire mitigation analysis."""

import argparse
import json
from pathlib import Path

from src.config import (
    BASELINE_BUDGET,
    TAU,
    LAMBDA_PARAM,
    DEFAULT_SOLVER,
    OUTPUT_DIR,
)

from src.data_preparation import build_master_county_table
from src.scenario_generator import build_scenarios
from src.optimization import solve_cvar_optimization
from src.sensitivity import run_budget_sensitivity
from src.visualization import generate_all_figures


def run_analysis(
    budget=BASELINE_BUDGET,
    tau=TAU,
    lambda_param=LAMBDA_PARAM,
    solver=DEFAULT_SOLVER,
    equity_weighted=True,
    output_dir=OUTPUT_DIR / "reproduced",
    generate_figures=True,
):
    """Execute the complete research pipeline."""

    output_dir = Path(output_dir)

    tables_dir = output_dir / "tables"
    scenarios_dir = output_dir / "scenarios"
    figures_dir = output_dir / "figures"

    for directory in [
        tables_dir,
        scenarios_dir,
        figures_dir,
    ]:
        directory.mkdir(parents=True, exist_ok=True)

    print("[1/5] Preparing county-level data...")

    master = build_master_county_table()

    print(f"      Counties: {len(master)}")

    print("[2/5] Generating wildfire scenarios...")

    master, scenarios, total_losses = build_scenarios(master)

    print(
        f"      Scenarios: "
        f"{scenarios['scenario'].nunique()}"
    )

    print(
        f"      County-scenario observations: "
        f"{len(scenarios):,}"
    )

    print("[3/5] Solving CVaR optimization...")

    results, losses, summary = solve_cvar_optimization(
        master,
        scenarios,
        budget=budget,
        tau=tau,
        lambda_param=lambda_param,
        solver=solver,
        equity_weighted=equity_weighted,
    )

    print(f"      Solver status: {summary['status']}")

    print("[4/5] Running budget sensitivity analysis...")

    sensitivity, allocations = run_budget_sensitivity(
        master,
        scenarios,
        tau=tau,
        lambda_param=lambda_param,
        solver=solver,
        equity_weighted=equity_weighted,
    )

    # Save all numerical outputs.
    master.to_csv(
        tables_dir / "county_parameters.csv",
        index=False,
    )

    scenarios.to_csv(
        scenarios_dir / "scenario_detail.csv",
        index=False,
    )

    total_losses.to_csv(
        scenarios_dir / "scenario_total_loss.csv",
        index=False,
    )

    results.to_csv(
        tables_dir / "optimal_allocation.csv",
        index=False,
    )

    losses.to_csv(
        tables_dir / "optimized_scenario_losses.csv",
        index=False,
    )

    sensitivity.to_csv(
        tables_dir / "budget_sensitivity.csv",
        index=False,
    )

    allocations.to_csv(
        tables_dir / "budget_allocations.csv",
        index=False,
    )

    with open(
        tables_dir / "optimization_summary.json",
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(summary, file, indent=4)

    print("[5/5] Generating research figures...")

    if generate_figures:

        paths = generate_all_figures(
            results,
            losses,
            summary,
            sensitivity,
            output_dir=figures_dir,
        )

        for path in paths:
            print(f"      Saved: {path.name}")

    else:
        print("      Figure generation skipped.")

    print("\n=== RESEARCH RESULTS ===")

    print(f"Solver: {summary['solver']}")

    print(
        f"Mitigation budget: "
        f"${budget / 1e9:.4f}B"
    )

    print(
        f"Actual spending: "
        f"${summary['mitigation_cost'] / 1e9:.4f}B"
    )

    print(
        f"Baseline CVaR: "
        f"${summary['baseline_cvar'] / 1e9:.6f}B"
    )

    print(
        f"Optimized CVaR: "
        f"${summary['optimized_cvar'] / 1e9:.6f}B"
    )

    print(
        f"CVaR reduction: "
        f"{summary['cvar_reduction_pct']:.4f}%"
    )

    print(f"\nOutputs saved to: {output_dir}")

    return summary


def main():
    parser = argparse.ArgumentParser(
        description="California wildfire mitigation optimization"
    )

    parser.add_argument(
        "--budget",
        type=float,
        default=BASELINE_BUDGET,
        help="Available mitigation budget in dollars.",
    )

    parser.add_argument(
        "--tau",
        type=float,
        default=TAU,
        help="CVaR confidence level.",
    )

    parser.add_argument(
        "--lambda-param",
        type=float,
        default=LAMBDA_PARAM,
        help="Risk objective coefficient.",
    )

    parser.add_argument(
        "--solver",
        default=DEFAULT_SOLVER,
        help="CVXPY solver name.",
    )

    parser.add_argument(
        "--no-equity",
        action="store_true",
        help="Disable socioeconomic equity weighting.",
    )

    parser.add_argument(
        "--no-figures",
        action="store_true",
        help="Skip figure generation.",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_DIR / "reproduced",
        help="Directory for generated research outputs.",
    )

    args = parser.parse_args()

    run_analysis(
        budget=args.budget,
        tau=args.tau,
        lambda_param=args.lambda_param,
        solver=args.solver,
        equity_weighted=not args.no_equity,
        output_dir=args.output_dir,
        generate_figures=not args.no_figures,
    )


if __name__ == "__main__":
    main()