# COVID-19 Vaccination Coverage in Africa

**Question:** which country characteristics are associated with the share of people fully vaccinated?

**Method:** linear regression with robust (HC3) standard errors on 51 countries and territories with complete data,
using log GDP per capita, Human Development Index, median age and log population density. Variance inflation
factors and Spearman correlations are reported as checks.

![Associations](output/coverage_associations.png)

## Findings
- Median age was the only clear association in the full sample: each extra year went with about 2.6 percentage points higher
  coverage (95% CI 0.9 to 4.2), holding the other variables constant.
- GDP, HDI and population density showed no clear independent association.
- The model explains only about 29% of the variation, so most differences are due to factors not included.
- **The result is fragile.** Without Mauritius and Seychelles (the two oldest populations), the median age estimate falls to 1.8 (95% CI -0.02 to 3.6) and variance explained drops to about 13% ([sensitivity check](output/sensitivity_results.txt)).

## Limitations
- Cross-country associations are not causal and say nothing about individuals.
- GDP and HDI overlap strongly (VIF 5.7 and 7.7), which makes their separate effects uncertain.
- Coverage is each country's latest reported value, so dates differ. Seven of 58 were dropped for missing data.
- Vaccine supply, delivery capacity and hesitancy are not measured.

Full output: [model results](output/model_results.txt)

**Run:** `pip install -r requirements.txt` then `python analysis.py`

**Data:** Our World in Data COVID-19 dataset (CC BY 4.0).
