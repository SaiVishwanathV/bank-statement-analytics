from pathlib import Path
import pandas as pd

df = pd.read_csv("data/parsed.csv")

payees = (df.dropna(subset=["Payee"])
            .groupby(["Payee", "Payee_Bank"])
            .agg(Count=("Amount", "size"), Debit=("Debit", "sum"), Credit=("Credit", "sum"))
            .sort_values(["Count", "Debit"], ascending=False)
            .reset_index())
payees["Category"] = ""

out = Path("data/payees.csv")
if out.exists():
    print("payees.csv already exists, not overwriting your labels")
else:
    payees.to_csv(out, index=False)

share = payees["Count"].cumsum() / payees["Count"].sum()
for n in (50, 100, 150):
    print(f"Top {n} rows cover {share.iloc[:n].iloc[-1]:.0%} of UPI transactions")