import sys
import pandas as pd

SID = int(sys.argv[1]) if len(sys.argv) > 1 else 2026201128
orders = pd.read_csv(f"orders_{SID}.csv")
customers = pd.read_json(f"customers_{SID}.jsonl", lines=True)

for name, df in [("orders", orders), ("customers", customers)]:
    print(f"\n===== {name} =====")
    print("shape:", df.shape)
    df.info()
    print(df.isna().sum())

print("\n", orders["status"].value_counts())
print("\n", customers["city"].value_counts())
print("\n", orders["amount"].describe())
print("\n", orders.sample(15, random_state=1))
