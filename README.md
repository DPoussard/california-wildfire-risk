# California Wildfire Risk and Optimal Mitigation Allocation

![Python](https://img.shields.io/badge/Python-3.12-blue)
[![Research Validation](https://github.com/DPoussard/california-wildfire-risk/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/DPoussard/california-wildfire-risk/actions/workflows/tests.yml)
![Optimization](https://img.shields.io/badge/Optimization-CVaR-orange)
![Solver](https://img.shields.io/badge/Solver-HiGHS-blue)

A scenario-based stochastic optimization framework for allocating public wildfire mitigation investments across California's 58 counties, incorporating catastrophic risk, socioeconomic vulnerability, and budget constraints.

**Authors:** David Poussard and Nerea Barranco
**Institution:** Columbia University
**Research area:** Operations Research, Risk Management, Insurance Economics and Public Policy
**Original research:** May 2026

[Read the original research paper](paper/Wildfire_Insurance___Public_Policy_final.pdf)

## Research Motivation

California's homeowners insurance market faces increasing pressure from catastrophic wildfire losses, insurer withdrawals, rising premiums, and growing reliance on residual insurance markets.

This research investigates how limited public resources can be allocated geographically to reduce extreme wildfire losses while accounting for differences in household financial vulnerability.

Rather than allocating mitigation subsidies uniformly, the framework identifies investments that offer the greatest reduction in socioeconomic-weighted tail risk relative to their cost.

## Key Research Questions

- How should public wildfire mitigation funding be allocated across California counties?
- How much catastrophic risk can be reduced under different budget constraints?
- How can socioeconomic vulnerability be incorporated into risk-based resource allocation?
- At what point do additional mitigation investments exhibit diminishing returns?

## Methodology

The computational framework combines four components:

1. **Data integration:** County-level housing exposure, wildfire risk, property values and household income.
2. **Monte Carlo simulation:** Generation of 500 annual wildfire scenarios across 58 counties using Bernoulli occurrence and Beta-distributed conditional damage.
3. **Stochastic optimization:** Allocation of mitigation investments through an equity-weighted Conditional Value-at-Risk (CVaR) objective.
4. **Sensitivity analysis:** Evaluation of mitigation budgets ranging from $0 to $10 billion.

The resulting simulation contains 29,000 county-scenario observations.

### Optimization Model

The decision variable $x_i \in [0,1]$ represents the proportion of high-risk housing receiving mitigation in county $i$.

The equity-weighted loss under scenario $s$ is:

$$
L_s(x)=\sum_{i=1}^{N}w_i A_{is}(1-\gamma_i x_i)
$$

where $A_{is}$ represents baseline economic exposure, $\gamma_i$ represents mitigation effectiveness, and $w_i$ is the socioeconomic weight:

$$
w_i=\frac{\bar I}{I_i}
$$

The optimization minimizes mitigation expenditure and catastrophic tail risk:

$$
\min_{x,\eta,\xi}
\sum_{i=1}^{N}c_iq_iH_ix_i+
\lambda\left(
\eta+\frac{1}{(1-\tau)S}
\sum_{s=1}^{S}\xi_s
\right)
$$

Subject to:

$$
\begin{aligned}
\sum_{i=1}^{N}c_iq_iH_ix_i &\leq B \\
\xi_s &\geq L_s(x)-\eta,\quad \forall s\\
\xi_s &\geq 0,\quad \forall s\\
0\leq x_i &\leq 1,\quad \forall i
\end{aligned}
$$

The model is formulated as a linear program and implemented using CVXPY with the open-source HiGHS solver.

## Main Results

Under the baseline calibration of a $5 billion mitigation budget, 90% CVaR confidence level, and 40% mitigation effectiveness:

| Metric | Result |
|---|---:|
| Counties modeled | 58 |
| Monte Carlo scenarios | 500 |
| County-scenario observations | 29,000 |
| High-risk housing exposure | 1.72 million units |
| Mitigation expenditure | $5.00 billion |
| Baseline equity-weighted CVaR | $10.137 billion |
| Optimized equity-weighted CVaR | $7.169 billion |
| Equity-weighted CVaR reduction | **29.28%** |
| Unweighted CVaR reduction under equity-weighted allocation | 27.51% |

### Budget Sensitivity

![Budget sensitivity](outputs/reproduced/figures/budget_cvar.png)

The results demonstrate diminishing marginal returns to mitigation expenditure.

| Available budget | Optimal spending | Optimized CVaR | CVaR reduction |
|---:|---:|---:|---:|
| $0B | $0B | $10.137B | 0.00% |
| $1B | $1B | $8.960B | 11.61% |
| $2.5B | $2.5B | $8.007B | 21.01% |
| $5B | $5B | $7.169B | 29.28% |
| $7.5B | $7.5B | $6.421B | 36.66% |
| $10B | $8.271B | $6.264B | 38.21% |

Under the specified objective function, the optimal allocation does not exhaust the $10 billion budget. Spending stabilizes at approximately $8.27 billion.

### Geographic Allocation

![County allocation](outputs/reproduced/figures/county_allocation.png)

Optimal investments are concentrated in counties combining substantial wildfire exposure, economic losses, and socioeconomic vulnerability.

### Catastrophic Tail Risk

![Tail risk comparison](outputs/reproduced/figures/tail_risk_comparison.png)

Targeted mitigation reduces the severity of extreme simulated wildfire losses. Under the baseline allocation, the maximum simulated equity-weighted loss decreases by 40%.

These results represent modeled outcomes under the specified assumptions, rather than empirical estimates of realized policy impacts.

## Robustness and Alternative Specifications

The baseline results were evaluated under alternative risk
confidence levels and socioeconomic weighting specifications.

| Specification | Baseline CVaR | Optimized CVaR | Reduction |
|---|---:|---:|---:|
| Equity-weighted, 90% CVaR | $10.137B | $7.169B | 29.28% |
| Unweighted, 90% CVaR | $9.879B | $7.090B | 28.23% |
| Equity-weighted, 95% CVaR | $14.713B | $10.028B | 31.84% |

All specifications use the same simulated wildfire scenarios,
a $5 billion mitigation budget, and a risk objective coefficient
of 10.

When evaluated using unweighted losses, the equity-weighted
allocation reduces CVaR by 27.51%, compared with 28.23%
when directly optimizing unweighted losses.

This difference of approximately 0.72 percentage points
suggests that incorporating socioeconomic vulnerability
comes at a relatively modest cost in unweighted tail-risk
efficiency under the baseline calibration.

These comparisons are conditional on the simulated scenarios
and model assumptions and should not be interpreted as
out-of-sample empirical validation.

## Repository Structure

```text
california-wildfire-risk/
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
├── paper/
├── src/
│   ├── config.py
│   ├── data_preparation.py
│   ├── scenario_generator.py
│   ├── optimization.py
│   ├── sensitivity.py
│   └── visualization.py
├── outputs/
│   ├── figures/
│   ├── scenarios/
│   └── reproduced/
│       ├── figures/
│       ├── scenarios/
│       └── tables/
├── tests/
├── run_analysis.py
├── requirements.txt
├── requirements-lock.txt
└── pytest.ini
```

## Installation and Reproduction

Python 3.12 is recommended.

Clone the repository:

```bash
git clone https://github.com/DPoussard/california-wildfire-risk.git
cd california-wildfire-risk
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the complete research pipeline:

```bash
python run_analysis.py
```

All generated tables, scenarios and figures are saved in `outputs/reproduced/`.

### Alternative Specifications

```bash
# Alternative mitigation budget
python run_analysis.py --budget 2500000000 --output-dir outputs/alternative_budget

# 95% CVaR confidence level
python run_analysis.py --tau 0.95 --output-dir outputs/cvar95

# Disable socioeconomic weighting
python run_analysis.py --no-equity --output-dir outputs/unweighted

# Skip figure generation
python run_analysis.py --no-figures
```

## Testing and Numerical Validation

The repository includes 49 automated tests covering:

- Data integrity and economic parameter construction.
- Monte Carlo simulation and deterministic reproducibility.
- Exact reproduction of archived wildfire scenarios within numerical tolerance.
- Empirical VaR and CVaR calculations.
- Optimization feasibility and objective consistency.
- Numerical regression against validated legacy results.
- Budget sensitivity and diminishing marginal returns.

Run the test suite:

```bash
python -m pytest -q
```

Validated locally using Python 3.12.3:

```text
49 passed in 4.30s
```

## Computational Reproducibility

The original research implementation was refactored into a modular Python framework with centralized configuration, an open-source optimization solver, automated testing, and a single-command execution pipeline.

The refactored implementation was compared directly against the available legacy optimization code.

| Reproducibility check | Result |
|---|---|
| Original county-scenario observations | 29,000 reproduced |
| Maximum scenario generation difference | 0 |
| Baseline loss vectors | Match |
| Baseline CVaR | Match |
| Optimized CVaR | Match |
| Objective function value | Match |
| Maximum allocation difference | $1.18 \times 10^{-15}$ |

### Note on the Original Paper

The original submitted paper reports approximately $8.3 billion in baseline CVaR and $5.9 billion following mitigation.

The available legacy implementation and the refactored implementation both produce $10.137 billion and $7.169 billion, respectively, under the preserved calibration.

The precise historical source of the discrepancy could not be established. Direct comparison confirms that it was not introduced by the refactoring.

The original paper is preserved unchanged for archival purposes. The numerical results and regenerated figures presented in this repository correspond to the validated computational implementation.

## Assumptions and Limitations

- Wildfire occurrence probabilities are illustrative simulated inputs rather than independently calibrated county-level annual hazard estimates.
- Conditional damage fractions are modeled using risk-tier-specific Beta distributions.
- Mitigation effectiveness is assumed to be uniform across counties.
- County-level aggregation does not capture within-county geographic or socioeconomic heterogeneity.
- Income-based weights represent a simplified measure of financial vulnerability.
- Results are conditional on the selected scenario sample and model calibration.
- The framework does not explicitly model insurer pricing, reinsurance, spatial wildfire dependence, or behavioral responses.

The framework is intended as a research and policy-analysis tool rather than an operational catastrophe model.

## Potential Research Extensions

- Calibration using historical wildfire perimeter and structure-loss data.
- Spatially correlated wildfire occurrence and severity.
- Alternative socioeconomic weighting schemes.
- Distributionally robust optimization.
- Out-of-sample evaluation of mitigation allocations.
- Multi-period mitigation investment planning.
- Integration with insurance pricing and public disaster assistance models.

## Citation

Poussard, D., and Barranco, N. (2026). Research on California wildfire insurance and optimal public mitigation allocation. Columbia University, IEOR 4505.

The original research paper is available in the `paper/` directory.
