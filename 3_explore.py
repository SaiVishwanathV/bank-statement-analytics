import pandas as pd

df = pd.read_csv("data/clean.csv")

# mask numbers, keep only the start of each narration
pattern = (df["Details"]
           .str.replace(r"\d+", "#", regex=True)
           .str.split("/").str[:2].str.join("/")
           .str[:25])

print(pattern.value_counts().head(30).to_string())