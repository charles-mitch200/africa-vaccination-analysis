"""What country characteristics are associated with COVID-19 vaccination coverage in Africa?"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor

URL = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv"
RAW = Path("data/owid-covid-data.csv")
OUT = Path("output")

if not RAW.exists():
    RAW.parent.mkdir(exist_ok=True)
    pd.read_csv(URL).to_csv(RAW, index=False)
raw = pd.read_csv(RAW)
africa = raw[raw.continent == "Africa"].sort_values("date")
# Latest available (last non-missing) value per country
d = africa.groupby("location")[["people_fully_vaccinated_per_hundred", "gdp_per_capita",
                                "human_development_index", "median_age", "population_density"]].last()
d.columns = ["coverage", "gdp", "hdi", "median_age", "density"]
n_all = len(d)
d = d.dropna()
d["log_gdp"], d["log_density"] = np.log(d.gdp), np.log(d.density)

model = smf.ols("coverage ~ log_gdp + hdi + median_age + log_density", d).fit(cov_type="HC3")
X = model.model.exog
vif = {name: variance_inflation_factor(X, i) for i, name in enumerate(model.model.exog_names) if i}
corr = d[["coverage", "gdp", "hdi", "median_age", "density"]].corr(method="spearman")["coverage"].drop("coverage")

OUT.mkdir(exist_ok=True)
d.to_csv(OUT / "analysis_data.csv")
(OUT / "model_results.txt").write_text(
    f"Countries used: {len(d)} of {n_all} (complete cases)\n\n{model.summary()}\n\n"
    "Variance inflation factors\n" + "".join(f"  {k}: {v:.2f}\n" for k, v in vif.items())
    + "\nSpearman correlation with coverage\n" + corr.round(2).to_string() + "\n")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
for ax, col, label in zip(axes, ["hdi", "median_age"], ["Human Development Index", "Median age (years)"]):
    ax.scatter(d[col], d.coverage)
    ax.plot(*zip(*sorted(zip(d[col], np.poly1d(np.polyfit(d[col], d.coverage, 1))(d[col])))), color="gray")
    ax.set_xlabel(label)
    if "Kenya" in d.index:
        ax.annotate("Kenya", (d.loc["Kenya", col], d.loc["Kenya", "coverage"]))
axes[0].set_ylabel("Fully vaccinated (% of population)")
fig.tight_layout()
fig.savefig(OUT / "coverage_associations.png", dpi=150)
print((OUT / "model_results.txt").read_text())

# Sensitivity check: the two oldest populations sit far from the rest
trimmed = d.drop(d.nlargest(2, "median_age").index)
check = smf.ols("coverage ~ log_gdp + hdi + median_age + log_density", trimmed).fit(cov_type="HC3")
(OUT / "sensitivity_results.txt").write_text(f"Without the two highest median ages\n\n{check.summary()}\n")
