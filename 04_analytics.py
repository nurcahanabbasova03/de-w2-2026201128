import pandas as pd

m = pd.read_pickle("merged.pkl")
print("merged:", m.shape)

# (a) Şəhər x ay gəlir pivotu (yalnız completed)
done = m[m["status"] == "completed"].copy()
done["ay"] = done["order_date"].dt.month
pivot = done.pivot_table(index="city", columns="ay", values="amount", aggfunc="sum").round(2)
print("\n(a) Şəhər x ay gəliri (completed):")
print(pivot.to_string())
pivot.to_csv("pivot_city_month.csv", encoding="utf-8-sig")

# (b) Müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianı
# Bütün (təmizlənmiş) sifarişlər üzrə, tarixə görə sıralanır
s = m.sort_values(["customer_id", "order_date", "order_id"])
s["n"] = s.groupby("customer_id").cumcount() + 1
first = s[s["n"] == 1].set_index("customer_id")["order_date"]
second = s[s["n"] == 2].set_index("customer_id")["order_date"]
gap = (second - first.reindex(second.index)).dt.days
print("\n(b) 2 və daha çox sifarişi olan müştəri:", len(gap))
print("(b) 1-ci və 2-ci sifariş arasındakı günlərin medianı:", gap.median())

# (c) Gəlirin ən çox olduğu ay və şəhər
by_month = done.groupby("ay")["amount"].sum()
by_city = done.groupby("city")["amount"].sum()
print("\n(c) Ən gəlirli ay:", by_month.idxmax(), "->", round(by_month.max(), 2))
print("(c) Ən gəlirli şəhər:", by_city.idxmax(), "->", round(by_city.max(), 2))
flat = pivot.stack()
print("(c) Ən gəlirli şəhər-ay cütü:", flat.idxmax(), "->", flat.max())