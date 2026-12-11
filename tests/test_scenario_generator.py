"""Tests for Monte Carlo wildfire scenario generation."""

import numpy as np
import pandas as pd

from src.config import SCENARIOS_DIR
from src.scenario_generator import build_scenarios


def test_scenario_count(simulation):
    _, scenarios, _ = simulation

    assert scenarios["scenario"].nunique() == 500


def test_county_scenario_observations(simulation):
    _, scenarios, _ = simulation

    assert len(scenarios) == 29_000

    assert not scenarios.duplicated(
        ["county", "scenario"]
    ).any()


def test_fire_probability_bounds(simulation):
    master, _, _ = simulation

    assert master["p_i"].between(
        0.005, 0.020
    ).all()


def test_risk_tier_distribution(simulation):
    master, _, _ = simulation

    counts = master["risk_tier"].value_counts()

    assert counts["low"] == 30
    assert counts["medium"] == 16
    assert counts["high"] == 12


def test_fire_indicator(simulation):
    _, scenarios, _ = simulation

    assert scenarios["fire"].isin([0, 1]).all()

    assert scenarios["fire"].sum() == 401


def test_burn_fraction_bounds(simulation):
    _, scenarios, _ = simulation

    assert scenarios[
        "burn_fraction_high_risk"
    ].between(0, 1).all()


def test_no_fire_implies_no_loss(simulation):
    _, scenarios, _ = simulation

    no_fire = scenarios.loc[scenarios["fire"] == 0]

    assert (no_fire["raw_loss"] == 0).all()

    assert (
        no_fire["burned_high_risk_structures"] == 0
    ).all()


def test_nonnegative_losses(simulation):
    _, scenarios, _ = simulation

    assert (scenarios["raw_loss"] >= 0).all()


def test_scenario_loss_aggregation(simulation):
    _, scenarios, totals = simulation

    expected = (
        scenarios.groupby("scenario")["raw_loss"]
        .sum()
        .sort_index()
    )

    actual = (
        totals.set_index("scenario")["total_raw_loss"]
        .sort_index()
    )

    np.testing.assert_allclose(actual, expected)


def test_deterministic_simulation(county_data, simulation):
    _, first, _ = simulation

    _, second, _ = build_scenarios(
        county_data.copy()
    )

    pd.testing.assert_frame_equal(first, second)


def test_original_scenario_reproduction(simulation):
    _, scenarios, _ = simulation

    original = pd.read_csv(
        SCENARIOS_DIR / "scenario_detail.csv"
    )

    keys = ["scenario", "county"]

    original = original.sort_values(keys).reset_index(drop=True)

    reproduced = scenarios.sort_values(keys).reset_index(drop=True)

    pd.testing.assert_frame_equal(
        original[keys],
        reproduced[keys],
        check_dtype=False,
    )

    columns = [
        "fire",
        "burn_fraction_high_risk",
        "burned_high_risk_structures",
        "raw_loss",
    ]

    np.testing.assert_allclose(
        original[columns],
        reproduced[columns],
        rtol=1e-9,
        atol=1e-8,
    )