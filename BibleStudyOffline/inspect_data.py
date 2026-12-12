import pandas as pd

df = pd.read_parquet("tagalog_bible_tl.parquet")

print("Bilang ng rows:", len(df))
print()
print("Mga column:", list(df.columns))
print()
print(df.head(3).to_string())