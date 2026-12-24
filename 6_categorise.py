import pandas as pd

df = pd.read_csv("data/parsed.csv")
keys = ["Payee", "Payee_Bank"]

# keep any labels you already typed
labels = pd.read_csv("data/payees.csv", dtype={"Category": str})[keys + ["Category"]]
df = df.merge(labels, on=keys, how="left")
df["Category"] = df["Category"].fillna("").str.strip()

def label(mask, name):
    df.loc[mask & (df["Category"] == ""), "Category"] = name

# non-UPI rows: the mode is the category
label(df["Mode"] != "UPI", df["Mode"])

# obvious names
rules = {
    "Food": r"SWIGG|ZOMAT|HOTEL|TIFFIN|BAKER|RESTAU|CAFE",
    "Groceries": r"BLINK|ZEPTO|KIRAN|SUPER ?M|\bMART\b",
    "Travel": r"IRCTC|RAPIDO|\bUBER|REDBUS|TSRTC|PETROL|FUEL",
    "Shopping": r"AMAZO|FLIPK|MEESH|MYNTR",
    "Recharge & Bills": r"AIRTEL|\bJIO",
    "Health": r"MEDIC|PHARM|APOLL|HOSPI",
}
for name, pattern in rules.items():
    label(df["Payee"].str.contains(pattern, na=False), name)

# clues from the UPI ID and behaviour
upi_id = df["Details"].str.extract(r"UPI/(?:CR|DR)/[^/]*/[^/]*/[^/]*/([^/]*)")[0].str.strip().str.lower()
qr = upi_id.str.contains(r"paytmqr|bharat|gpay-|^q\d", na=False) & (df["Debit"] > 0)
label(df["Payee"].isin(df.loc[qr, "Payee"]), "Local Merchants")

two_way = set(df.loc[df["Debit"] > 0, "Payee"].dropna()) & set(df.loc[df["Credit"] > 0, "Payee"].dropna())
label(df["Payee"].isin(two_way), "Transfers with People")

typical = df.groupby("Payee")["Amount"].transform("median")
label((df["Debit"] > 0) & (typical <= 150), "Small Payments")
label(df["Debit"] > 0, "Other Payments")
label(df["Credit"] > 0, "Money Received")

df.to_csv("data/categorised.csv", index=False)
print(df.groupby("Category")[["Debit", "Credit"]].agg(["count", "sum"]).round(0).to_string())