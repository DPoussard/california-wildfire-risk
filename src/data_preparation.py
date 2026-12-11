"""County-level data preparation for wildfire risk optimization."""

import numpy as np
import pandas as pd
from pathlib import Path

from src.config import (
    HIGH_RISK_FILE,
    HOUSING_FILE,
    HOME_PRICE_FILE,
    INCOME_FILE,
    KAPPA,
    PUBLIC_AID_SHARE,
    MITIGATION_COST_PER_STRUCTURE,
    MAX_DAMAGE_REDUCTION,
)


def load_high_risk_data(path: Path) -> pd.DataFrame:
    """Load county-level wildfire exposure data."""
    df = pd.read_csv(path)
    df = df.rename(columns={"county_name": "county"})
    df["county"] = df["county"].astype(str).str.strip()

    for col in ["dwelling_units", "high"]:
        df[col] = (
            df[col].astype(str)
            .str.replace(",", "", regex=False)
            .astype(float)
        )

    df["pct_high"] = (
        df["pct_high"].astype(str)
        .str.replace("%", "", regex=False)
        .astype(float) / 100.0
    )

    return df[["county", "dwelling_units", "high", "pct_high"]]


def load_housing_data(path: Path) -> pd.DataFrame:
    """Load official county-level housing stock."""
    df = pd.read_excel(
        path,
        sheet_name="E-1H CountyState2025",
        header=4,
    )

    df.columns = [
        "county",
        "housing_2024",
        "housing_2025",
        "pct_change",
    ]

    df = df.dropna(subset=["county"]).copy()
    df["county"] = df["county"].astype(str).str.strip()
    df = df[df["county"] != "California"].copy()

    df["housing_2025"] = pd.to_numeric(
        df["housing_2025"], errors="coerce"
    )

    df = df.dropna(subset=["housing_2025"])

    return df[["county", "housing_2025"]]


def load_home_price_data(path: Path) -> pd.DataFrame:
    """Load county-level median property values."""
    df = pd.read_csv(path)
    df["county"] = df["county"].astype(str).str.strip()

    df["median_home_price_2025Q3"] = (
        df["median_home_price_2025Q3"]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("$", "", regex=False)
        .astype(float)
    )

    return df[["county", "median_home_price_2025Q3"]]


def load_income_data(path: Path):
    """Load county income and statewide reference income."""
    df = pd.read_excel(path).iloc[:, :2].copy()
    df.columns = ["county", "I_i"]

    df["I_i"] = (
        df["I_i"].astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.strip()
        .astype(float)
    )

    df["county"] = df["county"].astype(str).str.strip()

    statewide = df[df["county"].str.lower() == "california"]

    if statewide.empty:
        raise ValueError("Statewide income observation not found.")

    I_bar = float(statewide["I_i"].iloc[0])

    df = df[df["county"].str.lower() != "california"].copy()

    df["county"] = df["county"].str.replace(
        " County", "", regex=False
    )

    return df[["county", "I_i"]], I_bar


def add_income_to_master_df(df: pd.DataFrame) -> pd.DataFrame:
    """Merge income data and calculate socioeconomic weights."""
    income, I_bar = load_income_data(INCOME_FILE)

    df = df.merge(
        income, on="county", how="left", validate="one_to_one"
    )

    df["income_missing"] = df["I_i"].isna()
    df["I_i"] = df["I_i"].fillna(I_bar)
    df["I_bar"] = I_bar
    df["equity_weight"] = df["I_bar"] / df["I_i"]

    return df


def validate_county_data(df: pd.DataFrame) -> None:
    """Validate county-level model inputs."""
    if df.empty:
        raise ValueError("County dataset is empty.")

    if df["county"].duplicated().any():
        raise ValueError("Duplicate county observations.")

    required = [
        "H_i", "q_i", "H_hr_i", "V_i",
        "G_i", "c_i", "gamma_i", "I_i",
        "I_bar", "equity_weight",
    ]

    values = df[required].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Missing or non-finite model parameters.")

    if not df["q_i"].between(0, 1).all():
        raise ValueError("Invalid high-risk housing shares.")

    if not df["gamma_i"].between(0, 1).all():
        raise ValueError("Invalid mitigation effectiveness.")

    if (df[["H_i", "V_i", "c_i", "I_i", "I_bar"]] <= 0).any().any():
        raise ValueError("Non-positive economic parameters.")

    if (df["G_i"] < 0).any():
        raise ValueError("Negative public recovery costs.")


def build_master_county_table() -> pd.DataFrame:
    """Construct the complete county-level model input table."""
    high_risk = load_high_risk_data(HIGH_RISK_FILE)
    housing = load_housing_data(HOUSING_FILE)
    prices = load_home_price_data(HOME_PRICE_FILE)

    df = high_risk.merge(
        housing, on="county", how="left", validate="one_to_one"
    )

    df = df.merge(
        prices, on="county", how="left", validate="one_to_one"
    )

    # Housing exposure
    df["H_i"] = df["housing_2025"]
    df["q_i"] = df["pct_high"]
    df["H_hr_i"] = df["q_i"] * df["H_i"]

    # Preserve the original median-price imputation
    median_price = df["median_home_price_2025Q3"].median()

    df["home_price_missing"] = (
        df["median_home_price_2025Q3"].isna()
    )

    df["median_home_price_2025Q3"] = (
        df["median_home_price_2025Q3"].fillna(median_price)
    )

    # Economic loss calibration
    df["V_i"] = KAPPA * df["median_home_price_2025Q3"]
    df["G_i"] = PUBLIC_AID_SHARE * df["V_i"]

    # Mitigation parameters
    df["c_i"] = MITIGATION_COST_PER_STRUCTURE
    df["gamma_i"] = MAX_DAMAGE_REDUCTION

    # Socioeconomic parameters
    df = add_income_to_master_df(df)

    validate_county_data(df)

    return df
