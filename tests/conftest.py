"""Shared fixtures for the wildfire research test suite."""

import pytest

from src.data_preparation import build_master_county_table
from src.scenario_generator import build_scenarios
from src.optimization import solve_cvar_optimization
from src.sensitivity import run_budget_sensitivity


@pytest.fixture(scope="session")
def county_data():
    return build_master_county_table()


@pytest.fixture(scope="session")
def simulation(county_data):
    return build_scenarios(county_data.copy())


@pytest.fixture(scope="session")
def baseline_solution(simulation):
    master, scenarios, _ = simulation

    return solve_cvar_optimization(
        master,
        scenarios,
    )


@pytest.fixture(scope="session")
def sensitivity_solution(simulation):
    master, scenarios, _ = simulation

    return run_budget_sensitivity(
        master,
        scenarios,
    )