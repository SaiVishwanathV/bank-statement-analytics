import pandas as pd

df = pd.read_csv("data/bank_stmnts.csv", dtype={"Ref No/Cheque No": str})

# dates
fmt = "%d/%m/%Y" if "/" in df["Date"].iloc[0] else "%Y-%m-%d"
df["Date"] = pd.to_datetime(df["Date"].str.strip(), format=fmt)

# text and numbers
df["Details"] = df["Details"].str.split().str.join(" ")
df["Balance"] = pd.to_numeric(df["Balance"].str.replace(r"[^\d.\-]", "", regex=True))
df[["Debit", "Credit"]] = df[["Debit", "Credit"]].fillna(0)

# restore minus signs on overdrawn balances
fixed = 0
for i in range(1, len(df)):
    exp = df.at[i - 1, "Balance"] + df.at[i, "Credit"] - df.at[i, "Debit"]
    if exp < 0 and abs(exp + df.at[i, "Balance"]) < 0.01:
        df.at[i, "Balance"] *= -1
        fixed += 1
print("Negative balances fixed:", fixed)

# balance check: previous + credit - debit = current
expected = df["Balance"].shift(1) + df["Credit"] - df["Debit"]
bad = df[(expected - df["Balance"]).abs() > 0.01]

df.to_csv("data/clean.csv", index=False)

print("Rows:", len(df))
print(f"Date range: {df['Date'].min():%d %b %Y} to {df['Date'].max():%d %b %Y}")
print("Debit transactions:", (df["Debit"] > 0).sum())
print("Credit transactions:", (df["Credit"] > 0).sum())
print("Dates in order:", df["Date"].is_monotonic_increasing)
print("Balance mismatches:", len(bad))
print("Mismatch rows in CSV:", (bad.index + 2).tolist()[:20])

# df["Expected"] = expected.round(2)
# df["Diff"] = (df["Balance"] - expected).round(2)
# cols = ["Date", "Debit", "Credit", "Balance", "Expected", "Diff"]

# for start, end in [(464, 471), (1315, 1319)]:
#     part = df.loc[start - 2 : end - 2, cols].copy()
#     part.index = part.index + 2   # show CSV row numbers
#     print(part.to_string(), "\n")

