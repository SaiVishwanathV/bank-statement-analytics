import pandas as pd

df = pd.read_csv("data/categorised.csv")
big = df[df["Category"].isin(["Transfers with People", "Other Payments"])]
print(big.groupby("Payee")[["Debit", "Credit"]].sum()
         .sort_values("Debit", ascending=False).head(15).round(0).to_string())