"""Configuration for the California wildfire mitigation model."""

from pathlib import Path

# Repository paths
ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

OUTPUT_DIR = ROOT_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"
SCENARIOS_DIR = OUTPUT_DIR / "scenarios"
TABLES_DIR = OUTPUT_DIR / "tables"

# Input datasets
HIGH_RISK_FILE = RAW_DIR / "High-risk_data.csv"
HOUSING_FILE = RAW_DIR / "Housing_units_2.xlsx"
HOME_PRICE_FILE = RAW_DIR / "median_home_price.csv"
INCOME_FILE = RAW_DIR / "Income.xlsx"

# Monte Carlo simulation
RANDOM_SEED = 42
N_SCENARIOS = 500

# Stylized annual wildfire probabilities
FIRE_PROB_MIN = 0.005
FIRE_PROB_MAX = 0.020

# Loss calibration
KAPPA = 2.2
PUBLIC_AID_SHARE = 0.0

# Mitigation assumptions
MITIGATION_COST_PER_STRUCTURE = 10_000
MAX_DAMAGE_REDUCTION = 0.40

# Conditional damage severity
PHI = 10

BURN_MEANS = {
    "low": 0.02,
    "medium": 0.05,
    "high": 0.15,
}

# Optimization parameters
BASELINE_BUDGET = 5_000_000_000
TAU = 0.90
LAMBDA_PARAM = 10.0
DEFAULT_SOLVER = "HIGHS"

# Budget sensitivity analysis
BUDGETS = [
    0,
    1e9,
    2.5e9,
    5e9,
    7.5e9,
    10e9,
]
