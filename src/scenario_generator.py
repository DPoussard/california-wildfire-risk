"""Monte Carlo generation of annual wildfire scenarios."""

import numpy as np
import pandas as pd

from src.config import (
    RANDOM_SEED,
    N_SCENARIOS,
    FIRE_PROB_MIN,
    FIRE_PROB_MAX,
    BURN_MEANS,
    PHI,
)


def assign_fire_probabilities(
    df: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Assign stylized annual county-level fire probabilities."""
    rng = np.random.default_rng(seed)
    df = df.copy()

    df["p_i"] = rng.uniform(
        FIRE_PROB_MIN,
        FIRE_PROB_MAX,
        size=len(df),
    )

    return df


def assign_risk_tiers(df: pd.DataFrame) -> pd.DataFrame:
    """Assign risk tiers and conditional Beta parameters."""
    df = df.copy()

    conditions = [
        df["q_i"] < 0.20,
        (df["q_i"] >= 0.20) & (df["q_i"] < 0.50),
        df["q_i"] >= 0.50,
    ]

    df["risk_tier"] = np.select(
        conditions,
        ["low", "medium", "high"],
        default="medium",
    )

    df["mu_i"] = df["risk_tier"].map(BURN_MEANS)
    df["phi_i"] = PHI

    df["alpha_i"] = df["mu_i"] * df["phi_i"]
    df["beta_i"] = (1.0 - df["mu_i"]) * df["phi_i"]

    return df


def generate_one_year_scenarios(
    df: pd.DataFrame,
    n_scenarios: int = N_SCENARIOS,
    seed: int = RANDOM_SEED,
):
    """Simulate independent county-level wildfire occurrences."""
    if n_scenarios <= 0:
        raise ValueError("Number of scenarios must be positive.")

    rng = np.random.default_rng(seed)
    records = []

    # Preserve the original simulation order for reproducibility.
    for s in range(n_scenarios):
        for _, row in df.iterrows():

            fire = rng.binomial(1, row["p_i"])

            if fire == 1:
                d_is = rng.beta(
                    row["alpha_i"],
                    row["beta_i"],
                )
            else:
                d_is = 0.0

            burned_structures = (
                fire * d_is * row["H_hr_i"]
            )

            raw_loss = burned_structures * (
                row["V_i"] + row["G_i"]
            )

            records.append({
                "scenario": s,
                "county": row["county"],
                "fire": fire,
                "burn_fraction_high_risk": d_is,
                "burned_high_risk_structures": burned_structures,
                "raw_loss": raw_loss,
            })

    scenario_df = pd.DataFrame(records)

    total_loss_df = (
        scenario_df.groupby("scenario", as_index=False)["raw_loss"]
        .sum()
        .rename(columns={"raw_loss": "total_raw_loss"})
    )

    return scenario_df, total_loss_df


def build_scenarios(
    df: pd.DataFrame,
    n_scenarios: int = N_SCENARIOS,
    seed: int = RANDOM_SEED,
):
    """Prepare simulation parameters and generate scenarios."""
    df = assign_fire_probabilities(df, seed=seed)
    df = assign_risk_tiers(df)

    scenario_df, total_loss_df = generate_one_year_scenarios(
        df,
        n_scenarios=n_scenarios,
        seed=seed,
    )

    return df, scenario_df, total_loss_df
