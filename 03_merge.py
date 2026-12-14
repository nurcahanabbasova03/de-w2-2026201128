import pandas as pd

orders = pd.read_pickle("orders_clean.pkl")
customers = pd.read_pickle("customers_clean.pkl")

print("orders:", orders.shape, "| customers:", customers.shape)
print("Müştəri ID təkrarı:", customers["customer_id"].duplicated().sum())

merged = orders.merge(
    customers,
    on="customer_id",
    how="left",
    validate="m:1",
    indicator=True,
)

print(merged["_merge"].value_counts())
orphans = merged[merged["_merge"] == "left_only"]
print("Müştərisi tapılmayan sifariş:", len(orphans))
print("Tapılmayan unikal customer_id:", orphans["customer_id"].nunique())
print("Ən kiçik/böyük tapılmayan ID:", orphans["customer_id"].min(), orphans["customer_id"].max())
print("Tapılmayanların məbləği:", round(orphans["amount"].sum(), 2))
print("Bütün sifarişlərin məbləği:", round(merged["amount"].sum(), 2))

# Qərar: müştərisi tapılmayan sifarişləri analitikadan çıxarırıq (şəhəri bilinmir)
b = len(merged)
merged = merged[merged["_merge"] == "both"].drop(columns="_merge")
print(f"Birləşmədən sonra: {b} -> {len(merged)} (təsir: {b - len(merged)})")

merged.to_pickle("merged.pkl")