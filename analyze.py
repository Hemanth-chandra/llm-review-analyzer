import pandas as pd

df = pd.read_csv("results.csv")

print(df.head())
print("Shape:", df.shape)

print(df["my_label"].value_counts())

matrix = pd.crosstab(df["my_label"], df["llm_label"])
print("\nConfusion matrix:")
print(matrix)

accuracy = (df["my_label"] == df["llm_label"]).mean()
print(f"\nAccuracy: {accuracy:.1%}")

mismatches = df[df["my_label"] != df["llm_label"]]
print("\nMismatches:")
print(mismatches[["review", "my_label", "llm_label", "reason"]])

print("\nAvg tokens per LLM label:")
print(df.groupby("llm_label")["tokens"].mean().round(0))