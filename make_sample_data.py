"""Creates SYNTHETIC sample data. Replace the CSV with a real dataset before submitting."""
import numpy as np, pandas as pd
r = np.random.default_rng(5)
rows = []
for d in pd.date_range("2025-01-01", "2026-06-30", freq="D"):
    for _ in range(4):
        cat = r.choice(["Electronics", "Home Appliances", "Groceries", "Fashion", "Beauty"])
        spend = r.uniform(500, 4000)
        rev = spend * r.uniform(5, 11) * (1.4 if cat == "Electronics" else 1)
        rows.append((d.date(), r.choice(["Cairo", "Alexandria", "Giza", "New Capital", "Mansoura"]), cat,
                     r.choice(["Store", "Online", "App"]), round(rev, 2), round(rev * r.uniform(.15, .35), 2),
                     round(spend, 2), round(r.uniform(3.4, 5), 1)))
pd.DataFrame(rows, columns="Date Branch Category Channel Revenue_EGP Profit_EGP Marketing_Spend_EGP Rating".split()
             ).to_csv("data/egypt_retail_sales.csv", index=False)
