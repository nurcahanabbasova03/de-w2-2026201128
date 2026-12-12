import sys
import csv
import pandas as pd

SID = int(sys.argv[1]) if len(sys.argv) > 1 else 1
orders = pd.read_csv(f"orders_{SID}.csv")
customers = pd.read_json(f"customers_{SID}.jsonl", lines=True)

log = []

def step(name, before, after, reason):
    log.append({
        "addım": name,
        "əvvəl_sətir": before,
        "sonra_sətir": after,
        "təsir_edən_sətir": before - after,
        "səbəb": reason,
    })
    print(f"{name}: {before} -> {after} (təsir: {before - after})")

# --- Addım 1: sifariş dublikatları ---
b = len(orders)
orders = orders.drop_duplicates()
step("orders_dublikat", b, len(orders), "Unikallıq: tam eyni sətirlər silindi")

# --- Addım 2: müştəri dublikatları ---
b = len(customers)
customers = customers.drop_duplicates()
step("customers_dublikat", b, len(customers), "Unikallıq: tam eyni müştəri sətirləri silindi")

pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
orders.to_pickle("orders_clean.pkl")
customers.to_pickle("customers_clean.pkl")
