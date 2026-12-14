import sys
import numpy as np
import pandas as pd

SID = int(sys.argv[1]) if len(sys.argv) > 1 else 2026201128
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

# --- Addım 3: boş məbləğ ---
b = len(orders)
orders = orders.dropna(subset=["amount"])
step("amount_bos", b, len(orders), "Tamlıq: N/A məbləğli sətirlər silindi (doldurmaq uydurma rəqəm yaradardı)")

# --- Addım 4: mənfi məbləğ ---
b = len(orders)
orders = orders[orders["amount"] > 0]
step("amount_menfi", b, len(orders), "Düzgünlük: mənfi məbləğ xəta kimi qiymətləndirildi, silindi")

# --- Addım 5: outlier (loqarifmik IQR) ---
lg = np.log(orders["amount"])
q1, q3 = lg.quantile([0.25, 0.75])
upper = float(np.exp(q3 + 3 * (q3 - q1)))
print(f"Loq-IQR yuxarı hədd: {upper:.2f}")
b = len(orders)
orders = orders[orders["amount"] <= upper]
step("amount_outlier", b, len(orders), f"Dəqiqlik: məbləğ > {upper:.2f} (log-şkalada Q3+3*IQR) olan sətirlər silindi")
# --- Addım 6: tarix ---
orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y", errors="coerce")
print("Parse olunmayan tarix:", orders["order_date"].isna().sum())
b = len(orders)
orders = orders[orders["order_date"] <= "2026-12-31"]
step("tarix_gelecek", b, len(orders), "Vaxtında olma: 2026-dan sonrakı (2027) tarixli sətirlər silindi")
# --- Addım 7: status ardıcıllığı ---
changed = int((orders["status"] != orders["status"].str.strip().str.lower()).sum())
orders["status"] = orders["status"].str.strip().str.lower()
log.append({
    "addım": "status_normallasma",
    "əvvəl_sətir": len(orders),
    "sonra_sətir": len(orders),
    "təsir_edən_sətir": changed,
    "səbəb": "Ardıcıllıq: Completed -> completed (hərf registri vahid edildi)",
})
print(f"status_normallasma: dəyişən sətir {changed}")
print(orders["status"].value_counts())

# --- Addım 8: şəhər ardıcıllığı ---
import unicodedata
city_map = {
    "baki": "Bakı", "bakı": "Bakı", "baku": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}
def norm_city(s):
    s = unicodedata.normalize("NFC", s).strip().lower()
    return city_map.get(s, s)
old_city = customers["city"].copy()
customers["city"] = customers["city"].map(norm_city)
changed = int((old_city != customers["city"]).sum())
log.append({
    "addım": "sheher_normallasma",
    "əvvəl_sətir": len(customers),
    "sonra_sətir": len(customers),
    "təsir_edən_sətir": changed,
    "səbəb": "Ardıcıllıq: 11 yazılış 4 şəhərə vahid edildi (Bakı, Gəncə, Sumqayıt, Lənkəran)",
})
print(f"sheher_normallasma: dəyişən sətir {changed}")
print(customers["city"].value_counts())

# --- Addım 9: telefon formatı ---
import re
def norm_phone(p):
    d = re.sub(r"\D", "", p)
    if d.startswith("994"):
        return "+" + d
    return "+994" + d.lstrip("0")
old_phone = customers["phone"].copy()
customers["phone"] = customers["phone"].map(norm_phone)
changed = int((old_phone != customers["phone"]).sum())
log.append({
    "addım": "telefon_normallasma",
    "əvvəl_sətir": len(customers),
    "sonra_sətir": len(customers),
    "təsir_edən_sətir": changed,
    "səbəb": "Ardıcıllıq: 3 telefon formatı vahid +994XXXXXXXXX formatına salındı",
})
print(f"telefon_normallasma: dəyişən sətir {changed}")
print(customers["phone"].head(5).tolist())
print("Uzunluqlar:", customers["phone"].str.len().value_counts().to_dict())

pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
orders.to_pickle("orders_clean.pkl")
customers.to_pickle("customers_clean.pkl")