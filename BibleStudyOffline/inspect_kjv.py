import pandas as pd

df = pd.read_csv("KJV.csv")

print("Bilang ng rows:", len(df))
print()
print("Mga column:", list(df.columns))
print()
print(df.head(3).to_string())