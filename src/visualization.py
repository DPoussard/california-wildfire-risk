"""Publication-quality figures for wildfire mitigation research."""

from math import tau
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

from src.config import FIGURES_DIR, TAU


BASELINE_COLOR = "#64748B"
MITIGATION_COLOR = "#167D78"
ACCENT_COLOR = "#C47B35"


def configure_style():
    """Apply a consistent academic plotting style."""
    plt.rcParams.update({
        "figure.figsize": (9, 5.5),
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titlesize": 14,
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.alpha": 0.20,
        "legend.frameon": False,
    })


def save_figure(fig, output_dir, filename):
    """Save a figure and release its memory."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    path = output_dir / filename

    fig.tight_layout()
    fig.savefig(
        path,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(fig)

    return path


def plot_budget_cvar(
    sensitivity,
    output_dir=FIGURES_DIR,
):
    """Plot optimized CVaR against the available budget."""

    fig, ax = plt.subplots()

    ax.plot(
        sensitivity["budget_billions"],
        sensitivity["optimized_cvar_billions"],
        color=MITIGATION_COLOR,
        marker="o",
        linewidth=2.5,
    )

    ax.set_title("Mitigation Budget and Wildfire Tail Risk")
    ax.set_xlabel("Available mitigation budget ($ billions)")
    confidence = sensitivity["tau"].iloc[0] * 100

    weight_label = (
        "Equity-weighted"
        if sensitivity["equity_weighted"].iloc[0]
        else "Unweighted"
    )

    ax.set_ylabel(
        f"{confidence:g}% {weight_label.lower()} CVaR ($ billions)"
    )

    return save_figure(
        fig, output_dir, "budget_cvar.png"
    )


def plot_budget_reduction(
    sensitivity,
    output_dir=FIGURES_DIR,
):
    """Plot percentage reduction in CVaR."""

    fig, ax = plt.subplots()

    ax.plot(
        sensitivity["budget_billions"],
        sensitivity["cvar_reduction_pct"],
        color=MITIGATION_COLOR,
        marker="o",
        linewidth=2.5,
    )

    ax.axhline(
        40,
        color=BASELINE_COLOR,
        linestyle="--",
        label="Theoretical maximum (40%)",
    )

    ax.set_title("Tail Risk Reduction by Mitigation Budget")
    ax.set_xlabel("Available mitigation budget ($ billions)")
    ax.set_ylabel("Reduction in CVaR")
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_ylim(bottom=0)
    ax.legend()

    return save_figure(
        fig, output_dir, "budget_risk_reduction.png"
    )


def plot_county_allocation(
    results,
    output_dir=FIGURES_DIR,
    top_n=15,
):
    """Plot counties receiving the largest allocations."""

    top = (
        results.nlargest(top_n, "mitigation_spending")
        .sort_values("mitigation_spending")
    )

    fig, ax = plt.subplots(figsize=(10, 7))

    spending = top["mitigation_spending"] / 1e6

    bars = ax.barh(
        top["county"],
        spending,
        color=MITIGATION_COLOR,
    )

    ax.bar_label(
        bars,
        fmt="%.0f",
        padding=4,
        fontsize=9,
    )

    ax.set_title("Optimal County-Level Mitigation Allocation")
    ax.set_xlabel("Mitigation spending ($ millions)")
    ax.set_ylabel("County")
    ax.set_xlim(0, spending.max() * 1.15)
    ax.grid(axis="y", visible=False)

    return save_figure(
        fig, output_dir, "county_allocation.png"
    )


def plot_loss_distribution(
    losses,
    output_dir=FIGURES_DIR,
    equity_weighted=True,
):
    """Compare the full distributions of scenario losses."""

    baseline = losses["baseline_loss"].to_numpy() / 1e9
    optimized = losses["optimized_loss"].to_numpy() / 1e9

    bins = np.linspace(
        0,
        max(baseline.max(), optimized.max()),
        45,
    )

    fig, ax = plt.subplots()

    ax.hist(
        baseline,
        bins=bins,
        alpha=0.55,
        color=BASELINE_COLOR,
        label="Before mitigation",
    )

    ax.hist(
        optimized,
        bins=bins,
        alpha=0.65,
        color=MITIGATION_COLOR,
        label="After mitigation",
    )

    ax.set_yscale("log")

    ax.set_title("Distribution of Simulated Wildfire Losses")
    weight_label = (
        "Equity-weighted" if equity_weighted else "Unweighted"
    )

    ax.set_xlabel(
        f"{weight_label} scenario loss ($ billions)"
    )
    ax.set_ylabel("Scenario frequency (log scale)")
    ax.legend()

    return save_figure(
        fig, output_dir, "loss_distribution.png"
    )


def plot_tail_comparison(
    losses,
    summary,
    output_dir=FIGURES_DIR,
    tau=TAU,
):
    """Compare the upper tails of both loss distributions."""

    baseline = np.sort(
        losses["baseline_loss"].to_numpy() / 1e9
    )

    optimized = np.sort(
        losses["optimized_loss"].to_numpy() / 1e9
    )

    n = len(baseline)

    tau = summary["tau"]
    start = int(np.floor(tau * n))

    ranks = np.arange(start + 1, n + 1)

    fig, ax = plt.subplots()

    ax.plot(
        ranks,
        baseline[start:],
        color=BASELINE_COLOR,
        linewidth=2,
        label="Before mitigation",
    )

    ax.plot(
        ranks,
        optimized[start:],
        color=MITIGATION_COLOR,
        linewidth=2,
        label="After mitigation",
    )

    ax.fill_between(
        ranks,
        optimized[start:],
        baseline[start:],
        color=MITIGATION_COLOR,
        alpha=0.15,
    )

    ax.axhline(
        summary["baseline_cvar"] / 1e9,
        color=BASELINE_COLOR,
        linestyle="--",
        label="Baseline CVaR",
    )

    ax.axhline(
        summary["optimized_cvar"] / 1e9,
        color=MITIGATION_COLOR,
        linestyle="--",
        label="Optimized CVaR",
    )

    ax.set_title("Comparison of Extreme Wildfire Losses")
    ax.set_xlabel("Scenario rank within sorted distribution")
    weight_label = (
        "Equity-weighted"
        if summary["equity_weighted"]
        else "Unweighted"
    )

    ax.set_ylabel(
        f"{weight_label} loss ($ billions)"
    )
    ax.legend()

    return save_figure(
        fig, output_dir, "tail_risk_comparison.png"
    )


def generate_all_figures(
    results,
    losses,
    summary,
    sensitivity,
    output_dir=FIGURES_DIR,
):
    """Generate all research figures."""

    configure_style()

    paths = [
        plot_budget_cvar(sensitivity, output_dir),
        plot_budget_reduction(sensitivity, output_dir),
        plot_county_allocation(results, output_dir),
        plot_loss_distribution(
            losses,
            output_dir,
            equity_weighted=summary["equity_weighted"],
        ),
        plot_tail_comparison(
            losses, summary, output_dir
        ),
    ]

    return paths