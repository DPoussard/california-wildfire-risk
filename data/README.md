# Data Documentation

This directory contains the county-level datasets used to construct the California wildfire mitigation optimization model.

## Raw Input Data

| File | Description |
|---|---|
| `High-risk_data.csv` | County-level housing exposure to high wildfire risk |
| `Housing_units_2.xlsx` | County-level housing stock estimates |
| `median_home_price.csv` | County-level median residential property values |
| `Income.xlsx` | County-level and statewide median household income |

The input files preserve the data used by the available original research implementation.

## Data Preparation

The datasets are merged at the county level to construct a master table covering all 58 California counties.

### Main Model Parameters

| Parameter | Description |
|---|---|
| `H_i` | Total county housing units |
| `q_i` | Proportion of housing classified as high-risk |
| `H_hr_i` | Estimated number of high-risk housing units |
| `V_i` | Estimated economic loss per affected structure |
| `G_i` | Additional public assistance loss component |
| `I_i` | County median household income |
| `I_bar` | Statewide median household income |
| `equity_weight` | Statewide-to-county income ratio |
| `c_i` | Mitigation cost per structure |
| `gamma_i` | Maximum proportional damage reduction |
| `p_i` | Illustrative annual wildfire occurrence probability |
| `risk_tier` | Low, medium or high wildfire exposure classification |
| `alpha_i`, `beta_i` | Conditional Beta damage distribution parameters |

## Missing Values

One county has a missing median property value. This observation is imputed using the median of the available county-level property values.

All counties have valid income observations in the baseline dataset.

Imputation indicators are retained in the generated master table.

## Baseline Calibration

| Parameter | Value |
|---|---:|
| Random seed | 42 |
| Annual scenarios | 500 |
| Annual fire probability range | 0.5%–2.0% |
| Economic loss multiplier | 2.2 |
| Mitigation cost per structure | $10,000 |
| Maximum damage reduction | 40% |
| Additional public aid component | 0 |
| Beta distribution concentration | 10 |
| Low-risk conditional mean damage | 2% |
| Medium-risk conditional mean damage | 5% |
| High-risk conditional mean damage | 15% |

Wildfire occurrence probabilities are generated from a uniform distribution over the specified range. These probabilities are illustrative assumptions and should not be interpreted as empirically calibrated county-level wildfire probabilities.

## Processed and Generated Data

The `processed/` directory contains archived intermediate data from the original implementation.

The `outputs/scenarios/` directory contains archived original simulation outputs used for reproducibility testing.

Running the research pipeline generates updated county parameters, simulated scenarios, mitigation allocations, sensitivity results and optimization summaries in `outputs/reproduced/`.

Archived inputs and scenario outputs are not overwritten by the default execution pipeline.

## Data Limitations

The model operates at the county level and does not explicitly represent individual property characteristics, spatial wildfire propagation, or within-county variation in socioeconomic vulnerability.

The included datasets represent the research input snapshot rather than a continuously updated data service.

Original publisher attribution and data collection details should be consulted in the accompanying research paper. Independent verification of dataset redistribution permissions has not been performed.