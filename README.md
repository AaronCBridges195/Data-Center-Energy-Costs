# Data Centers and Residential Electricity Prices

Estimating how much the mass development of data centers has raised residential electricity prices, using a difference-in-differences comparison of Virginia and Wisconsin from January 2010 to August 2026.

## The question

Critics of data center expansion argue that these facilities draw so much power from state grids that they drive up electricity costs for residents. Putting a number on that effect matters to policymakers, utilities and industry leaders weighing new projects. It is hard to measure directly, because developers can keep each facility's exact electricity use private.

This project measures the effect at the state level instead: it compares residential prices in a state with heavy data center development to prices in a similar state with very little.

## Approach

- **Treatment and control states.** Using data center counts from Cleanview Market Intelligence, the study defines *mass development* as 200 or more planned, under-construction or operating data center campuses, and *underdevelopment* as fewer than 30. Virginia (265 campuses) is the treatment state and Wisconsin (10) the control.
- **Treatment date.** January 1, 2019 marks the first surge in data center development across the U.S.
- **Parallel trends.** Before 2019, residential prices rose at similar rates in both states: 1.48 percentage points a year in Virginia and 1.59 in Wisconsin. From 2019 on, Virginia's trend rose faster (5.73 points a year against 5.15).
- **Difference-in-differences.** The models regress the logged average monthly residential price (cents per kWh) on `treat_post`, which equals 1 for Virginia from January 2019 onward and 0 otherwise.

### Models

| Model | Specification |
|---|---|
| Naive OLS | `log_resprice ~ treat_post` |
| Fixed Effects 1 (preferred) | `log_resprice ~ treat_post` + state and month fixed effects |
| Fixed Effects 2 | Fixed Effects 1 + `log_rescust`, the logged number of residential customers, to control for population growth |

The fixed-effects models use kernel (HAC) standard errors. Fixed Effects 1 is preferred: the state fixed effects already absorb most of what `log_rescust` captures, and adding it barely changes the estimate while costing precision. Fixed Effects 2 serves as a robustness check. The script also runs one more OLS check that adds an indicator for the 2022 price shock.

## Results

All models use 400 state-months (2 states, January 2010 to August 2026). The 16 observations from 2026 are preliminary.

| Model | Effect (log points) | t-statistic | 95% CI | R² |
|---|---|---|---|---|
| Naive OLS | 0.0201 | 1.081 | [-0.0164, 0.0565] | 0.0029 |
| **Fixed Effects 1** | **0.0369** | **3.045** | **[0.0130, 0.0608]** | **0.2167** |
| Fixed Effects 2 | 0.0407 | 2.608 | [0.0099, 0.0715] | 0.2179 |

The preferred model estimates that mass data center development raised Virginia's residential electricity price by **3.76%** relative to Wisconsin, statistically significant at the 1% level (p = 0.0026). For 2019 to 2025, that implies:

| Measure | Estimate |
|---|---|
| Price increase | about 0.5¢ per kWh |
| Share of Virginia's 2019–2025 price increase attributable to data centers | 18.49% |
| Added cost per residential customer | $62.02 per year |
| Added cost to all Virginia residential customers | $1.55 billion in total, about $222 million per year |

These figures hold household electricity use at observed levels and assume Wisconsin is a valid counterfactual for Virginia.

## Limitations

- **Statewide averages** can hide local effects; households near data centers may face larger increases because of transmission constraints.
- **Mass development only.** The model compares heavy and light development, so it says little about individual facilities or gradual growth.
- **Parallel trends and precision.** The two states might have diverged even without data centers, and with only two states the estimate is imprecise.
- **Residential use only.** The cost estimates hold household use constant and leave out commercial, industrial and transportation demand.

## Files

| File | Contents |
|---|---|
| `Final_Project_Data_Centers.py` | Loads and cleans the EIA data, plots the parallel-trends check, fits the models and computes the final price effect |
| `sales_revenue.xlsx` | EIA monthly electricity sales, revenue, customers and average price by state and sector (see below). The script uses the `Monthly-States` sheet |

## Running it

```bash
pip install numpy pandas statsmodels matplotlib seaborn linearmodels openpyxl
python Final_Project_Data_Centers.py
```

Run it from the folder holding `sales_revenue.xlsx`. The script shows the trend plots, prints each model's summary, and ends with the price effect and Virginia's actual and counterfactual average prices after 2019.

## Data sources and credit

- **Electricity prices, sales and customers:** U.S. Energy Information Administration, Form EIA-861M (formerly EIA-826), *Monthly Electric Power Industry Report*, sales and revenue data by state. https://www.eia.gov/electricity/data/eia861m/ — `sales_revenue.xlsx` is EIA's published workbook.
- **Data center counts:** Cleanview Market Intelligence, data center population estimates by state. https://cleanview.co/data-centers/us

## Authors

Aaron C. Bridges and Fahad Alolayan. ECN 565 final project, Fall 2026.
