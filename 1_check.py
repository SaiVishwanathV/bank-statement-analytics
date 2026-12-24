import pandas as pd

df = pd.read_csv("data/bank_stmnts.csv")
print(df.shape)
print(df.columns.tolist())
print(df.dtypes)
print(df.isna().sum())