#========================================
#Import Packages
#========================================

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
import seaborn as sns
from linearmodels.iv import IV2SLS
from linearmodels.panel import PanelOLS

#========================================
#Load/Sort Data
#========================================

sales = pd.read_excel('sales_revenue.xlsx', sheet_name='Monthly-States',
                      header=None, skiprows=3)

sectors = ["res", "com", "ind", "trn", "tot"]
measures = ["rev", "sales", "cust", "price"]
sales.columns = ["year", "month", "state", "status"] + \
             [f"{s}_{m}" for s in sectors for m in measures]

sales = sales[pd.to_numeric(sales["year"], errors="coerce").notna()]
num_cols = ["year", "month"] + [f"{s}_{m}" for s in sectors for m in measures]
sales[num_cols] = sales[num_cols].apply(pd.to_numeric, errors="coerce")
sales["date"] = pd.to_datetime(dict(year=sales["year"], month=sales["month"], day=1))

#========================================
# Parallel trends: VA vs. WI
#========================================

periods = {"Pre-treatment": sales["year"] < 2019,
           "Post-treatment": sales["year"] >= 2019}

for label, mask in periods.items():
    fig, ax = plt.subplots(figsize=(10, 5))

    for state in ["VA", "WI"]:
        sub = sales[mask & (sales["state"] == state)].sort_values("date")
        base = sub.loc[sub["year"] == sub["year"].min(), "res_price"].mean() 
        pct = (sub["res_price"] / base - 1) * 100
        t = np.arange(len(sub))                                       

        slope, intercept = np.polyfit(t, pct, 1)
        line, = ax.plot(sub["date"], pct, alpha=0.8, label=f"{state} monthly % change")
        ax.plot(sub["date"], intercept + slope * t, "--", color=line.get_color(), linewidth=2,
                label=f"{state} trend ({slope * 12:.2f} pp per year)")

    ax.axhline(0, color="gray", linewidth=0.8)
    ax.set_title(f"VA vs. WI: % Change in Residential Electricity Price ({label})")
    ax.set_ylabel("% change from first-year average price")
    ax.grid(alpha=0.3)
    ax.legend()
    plt.tight_layout()
    plt.show()

#========================================
#DiD model with WI as PT
#========================================

va_wi = sales[sales['state'].isin(['VA','WI'])].copy()
va_wi['in_va'] = (va_wi['state'] == 'VA').astype(int)
va_wi['log_resprice'] = np.log(va_wi['res_price'])
va_wi['post'] = (va_wi['year'] >= 2019).astype(int)
va_wi['shock'] = (va_wi['year'] == 2022).astype(int)
va_wi['treat_post']= va_wi['in_va'] * va_wi['post']
va_wi['log_rescust'] = np.log(va_wi['res_cust'])
va_wi = va_wi.sort_values(['state', 'date'])
va_wi['price_diff'] = va_wi.groupby('state')['res_price'].diff()

panel = va_wi.set_index(['state','date']).sort_index()

naive_OLS = smf.ols('log_resprice ~ treat_post', data = va_wi).fit()
print(naive_OLS.summary())

OLS_2 = smf.ols('log_resprice ~ treat_post + shock + log_rescust', data = va_wi).fit()
print(OLS_2.summary())

FE_OLS_1 = PanelOLS.from_formula('log_resprice ~ treat_post + EntityEffects + TimeEffects', data = panel).fit(cov_type='kernel')
print(FE_OLS_1.summary)

FE_OLS_2 = PanelOLS.from_formula('log_resprice ~ treat_post + EntityEffects + TimeEffects + log_rescust', data = panel).fit(cov_type='kernel')
print(FE_OLS_2.summary)

#========================================
#Ultimate Effect
#========================================

beta = FE_OLS_1.params["treat_post"]

changes = {}
for s in ["VA", "WI"]:
    sub = va_wi[va_wi["state"] == s]
    changes[s] = sub.loc[sub["post"] == 1, "log_resprice"].mean() - \
                 sub.loc[sub["post"] == 0, "log_resprice"].mean()

va_total = changes["VA"]
share = beta / va_total * 100

print(f"VA total change:        {va_total:.4f} log pts ({(np.exp(va_total)-1)*100:.1f}%)")
print(f"WI change (counterfactual): {changes['WI']:.4f} log pts ({(np.exp(changes['WI'])-1)*100:.1f}%)")
print(f"DiD effect:             {beta:.4f} log pts ({(np.exp(beta)-1)*100:.1f}%)")
print(f"Share of VA's increase attributable to data centers: {share:.1f}%")

va_post = va_wi[(va_wi["state"] == "VA") & (va_wi["post"] == 1)]
actual_avg = va_post["res_price"].mean()
counterfactual_avg = (va_post["res_price"] * np.exp(-beta)).mean()

print(f"Actual VA avg post-period price:         {actual_avg:.2f} ¢/kWh")
print(f"Counterfactual (no data center effect):  {counterfactual_avg:.2f} ¢/kWh")
print(f"Difference:                              {actual_avg - counterfactual_avg:.2f} ¢/kWh")
