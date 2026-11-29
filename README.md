# Vaccine Supply Chain Resilience: A System Dynamics Model

A Vensim model that shows how supply and demand shocks spread through a vaccine
supply chain, and which policies make the chain more resilient.

Course project for *Systems Analysis*, Department of Industrial Engineering,
Sharif University of Technology. Supervised by Dr. Mehdi Bastan.

## Team

- Sara Yadegari
- Raha Sajjadifar
- Aylin Ayati

## Problem

Vaccine supply chains are fragile. Limited production capacity, dependence on a
few raw-material suppliers, short shelf life and long delays mean that one
disruption can cause shortages for months, as COVID-19 showed. Simply adding
capacity is often not enough. This project asks which policy works best, and why.

## Model

![Model structure](results/model_structure.png)

- Stock-and-flow model in Vensim with 5 stocks: vaccine inventory, raw material
  inventory, production capacity, strategic reserve and cumulative shortage.
- The causal loop diagram has 1 reinforcing and 8 balancing feedback loops
  (see `model/CLD.mdl`).
- Time unit is one month, horizon 120 months, time step 0.125 month.
- A supply disruption hits from month 12 to month 36.
- Two key indicators: **service level** (share of demand met) and **resilience
  index** (60% service level + 40% remaining absorptive capacity).
- Assumptions: deterministic, single product, no financial constraints.

## Baseline behavior

![Baseline behavior](results/baseline_behavior.png)

The shortage does not start with the disruption. It appears around month 19,
after the buffers (vaccine inventory and strategic reserve) are used up.

![Bottleneck](results/bottleneck_baseline.png)

During the disruption, production falls far below capacity. The active bottleneck
is raw-material inflow, not production capacity, which is why adding capacity
alone does not help.

## Policy scenarios

| # | Scenario | What changes | Model file |
|---|---|---|---|
| 1 | Baseline | nothing | `01_scenario1_baseline.mdl` |
| 2 | Supplier diversification | supplier diversity 0.4 to 0.8 | `02_scenario2_supplier_diversity.mdl` |
| 3 | Strategic reserve | reserve target and initial level 300k to 600k doses | `03_scenario3_strategic_reserve.mdl` |
| 4 | Capacity expansion | production capacity 100k to 150k doses/month | `04_scenario4_capacity_expansion.mdl` |
| 5 | Agile distribution | distribution time 1 to 0.5 month | `05_scenario5_agile_distribution.mdl` |
| 6 | Combined policy | scenarios 2 + 3 + 4 + 5 together | `06_scenario6_combined.mdl` |
| 7 | Dual shock (stress test) | adds a 6-month demand surge of +50% at month 12 | `11_scenario7_dual_shock.mdl` |

![Scenario comparison](results/scenario_comparison.png)

## Results

| Scenario | Min. service level | Cumulative shortage (doses) | Min. resilience index |
|---|---|---|---|
| 1. Baseline | 0.819 | 265,345 | 0.578 |
| 2. Supplier diversification | 0.877 | 172,646 | 0.692 |
| 3. Strategic reserve | 0.819 | 265,345 | 0.800 |
| 4. Capacity expansion | 0.819 | 266,975 | 0.577 |
| 5. Agile distribution | 0.824 | 235,670 | 0.573 |
| 6. Combined policy | 0.879 | 128,750 | 0.907 |
| 7. Dual shock | 0.644 | 478,281 | 0.429 |

(The same table is in `results/scenario_summary.csv`.)

![Scenario summary](results/scenario_summary.png)

### Key findings

- **The combined policy is best on all three indicators.** It cuts cumulative
  shortage by 51.5% compared with the baseline.
- **If only one policy is affordable, choose supplier diversification.** It is the
  only single policy that acts on the active bottleneck (raw-material inflow) and
  removes about 35% of the shortage by itself.
- **Do not expand capacity before securing raw-material inflow.** Otherwise it
  only creates idle capacity (scenario 4 is no better than the baseline).
- **A larger strategic reserve does not reduce the shortage, but it raises the
  resilience index** (0.578 to 0.800) because it buys time.
- **Agile distribution is a trade-off.** It reduces the shortage by about 11% but
  halves the buffer depth, so the system is more exposed to the next shock.
- **Under a dual shock the reserve is fully used up** (see below), which shows why
  buffers and supply security are complements, not substitutes.

![Dual shock](results/dual_shock.png)

## Model validation

Tests are in `model/tests/`:

- `07_test_no_disruption.mdl`: no disruption, system must stay at equilibrium
- `08_test_zero_capacity.mdl`: zero initial capacity
- `09_test_zero_diversity.mdl`: zero supplier diversity
- `10_test_zero_reserve.mdl`: zero strategic reserve

Other tests done in the project: structural check, dimensional consistency
(Vensim Units Check), mass conservation, integration (time step) error, base
behavior reproduction, and sensitivity analysis.

## Repository structure

```
model/            Vensim models: CLD, baseline and scenarios 2-7
model/tests/      extreme-condition tests
results/          figures (English) and scenario_summary.csv
scripts/          Python code used to regenerate the English figures
```

## Limitations

The model is deterministic and single-product, and it is not calibrated with real
data. It is meant for structural insight and policy comparison, not for exact
forecasting. The full project report is in Persian and is not included here.

## Tools

Vensim (system dynamics modeling and simulation), Python (numpy, pandas,
matplotlib) for the figures.

## Future work

- Add random and seasonal demand to test resilience under uncertainty.
- Make supplier diversity and organizational learning endogenous feedback loops.
- Extend the model to parallel producers and a multi-echelon distribution
  network (this would allow the bullwhip effect to appear).
- Add cost variables and use optimization to minimize total cost.
- Calibrate the model with real COVID-19 data.
- Run Monte Carlo sensitivity analysis to find the best mix of the four policies.

## References

- Abbasian, P., Torabi, S. A., & Mansouri, S. A. (2023). Modeling a closed-loop
  vaccine supply chain with transshipments to minimize wastage and threats to
  the public: A system dynamics approach. *Socio-Economic Planning Sciences, 87*, 101555.
- Barlas, Y. (1996). Formal aspects of model validity and validation in system
  dynamics. *System Dynamics Review, 12*(3), 183-210.
- Forrester, J. W. (1961). *Industrial Dynamics*. MIT Press.
- Hay, M., Teichert, A., Kilz, S., & Vosen, A. (2025). Resilience in the vaccine
  supply chain: Learning from the COVID-19 pandemic. *Vaccines, 13*(2), 142.
- Ponomarov, S. Y., & Holcomb, M. C. (2009). Understanding the concept of supply
  chain resilience. *The International Journal of Logistics Management, 20*(1), 124-143.
- Sterman, J. D. (2000). *Business Dynamics: Systems Thinking and Modeling for a
  Complex World*. McGraw-Hill.
