import numpy as np
import pandas as pd

df = pd.read_csv("data/clean.csv", dtype={"Ref No/Cheque No": str})
d = df["Details"]

# payment mode (the first match wins)
rules = {
    "UPI Reversal/Refund": r"UPI/(?:REF|DRC|REVERSAL)",
    "UPI": r"UPI/(?:CR|DR)/",
    "NEFT": r"NEFT",
    "Interest": r"INTERES",
    "Cash Deposit": r"CASH DEPOSIT",
    "Bank Charge": r"ATMCard AMC|INSUFFICIENT BAL",
    "ATM Withdrawal": r"ATM WDL",
}
df["Mode"] = np.select([d.str.contains(p) for p in rules.values()],
                       list(rules.keys()), default="Other")

# payee and bank from UPI narrations
parts = d.str.extract(r"UPI/(?:CR|DR)/[^/]*/([^/]*)/([^/]*)/")
df["Payee"] = parts[0].str.strip().str.upper()
df["Payee_Bank"] = parts[1].str.strip().str.upper()

df["Type"] = np.where(df["Debit"] > 0, "Debit", "Credit")
df["Amount"] = df["Debit"] + df["Credit"]

df.to_csv("data/parsed.csv", index=False)

print(df["Mode"].value_counts().to_string())
upi = df["Mode"] == "UPI"
print("UPI rows without a payee:", df.loc[upi, "Payee"].isna().sum())
print("Unique payees:", df["Payee"].nunique())