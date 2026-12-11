"""Tests for county-level data preparation."""

import numpy as np


def test_county_coverage(county_data):
    assert len(county_data) == 58
    assert county_data["county"].nunique() == 58


def test_total_housing_units(county_data):
    assert np.isclose(
        county_data["H_i"].sum(),
        14_949_001,
    )


def test_high_risk_housing_units(county_data):
    assert np.isclose(
        county_data["H_hr_i"].sum(),
        1_717_279.513,
    )


def test_risk_fraction_bounds(county_data):
    assert county_data["q_i"].between(0, 1).all()


def test_high_risk_housing_calculation(county_data):
    expected = county_data["H_i"] * county_data["q_i"]

    np.testing.assert_allclose(
        county_data["H_hr_i"],
        expected,
    )


def test_positive_economic_parameters(county_data):
    columns = ["H_i", "V_i", "I_i", "I_bar", "c_i"]

    assert (county_data[columns] > 0).all().all()


def test_equity_weight_calculation(county_data):
    expected = county_data["I_bar"] / county_data["I_i"]

    np.testing.assert_allclose(
        county_data["equity_weight"],
        expected,
    )


def test_missing_value_imputation(county_data):
    assert county_data["home_price_missing"].sum() == 1
    assert county_data["income_missing"].sum() == 0

    assert county_data["V_i"].notna().all()
    assert county_data["I_i"].notna().all()


def test_statewide_median_income(county_data):
    assert np.allclose(
        county_data["I_bar"],
        96_334,
    )


def test_mitigation_effectiveness(county_data):
    assert np.allclose(
        county_data["gamma_i"],
        0.40,
    )