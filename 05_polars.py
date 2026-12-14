import sys, time, statistics, unicodedata
import numpy as np
import pandas as pd
import polars as pl

SID = int(sys.argv[1]) if len(sys.argv) > 1 else 2026201128
CITY_MAP = {
    "baki": "Bakı", "bakı": "Bakı", "baku": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}


def norm_city(s):
    s = unicodedata.normalize("NFC", s).strip().lower()
    return CITY_MAP.get(s, s)


# ---------------- pandas: təmizləmə + 4(a) ----------------
def pandas_pipe():
    o = pd.read_csv(f"orders_{SID}.csv").drop_duplicates()
    c = pd.read_json(f"customers_{SID}.jsonl", lines=True).drop_duplicates()
    o = o.dropna(subset=["amount"])
    o = o[o["amount"] > 0]
    lg = np.log(o["amount"])
    q1, q3 = lg.quantile([0.25, 0.75])
    o = o[o["amount"] <= np.exp(q3 + 3 * (q3 - q1))].copy()
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o = o[o["order_date"] <= "2026-12-31"].copy()
    o["status"] = o["status"].str.strip().str.lower()
    c["city"] = c["city"].map(norm_city)
    m = o.merge(c[["customer_id", "city"]], on="customer_id", how="inner")
    done = m[m["status"] == "completed"].copy()
    done["ay"] = done["order_date"].dt.month
    return done.pivot_table(index="city", columns="ay", values="amount", aggfunc="sum").round(2)


# ---------------- Polars lazy: təmizləmə + 4(a) ----------------
def polars_plan():
    orders = (
        pl.scan_csv(f"orders_{SID}.csv", null_values=["N/A"], schema_overrides={"amount": pl.Float64})
        .unique(maintain_order=True)
        .drop_nulls("amount")
        .filter(pl.col("amount") > 0)
    )
    lg = pl.col("amount").log()
    q1 = lg.quantile(0.25, interpolation="linear")
    q3 = lg.quantile(0.75, interpolation="linear")
    orders = (
        orders.filter(pl.col("amount") <= (q3 + 3 * (q3 - q1)).exp())
        .with_columns(
            pl.col("order_date").str.to_date("%d.%m.%Y"),
            pl.col("status").str.strip_chars().str.to_lowercase(),
        )
        .filter(pl.col("order_date") <= pl.date(2026, 12, 31))
    )
    customers = (
        pl.scan_ndjson(f"customers_{SID}.jsonl")
        .unique(maintain_order=True)
        .with_columns(pl.col("city").str.strip_chars().str.to_lowercase().replace(CITY_MAP))
        .select("customer_id", "city")
    )
    return (
        orders.join(customers, on="customer_id", how="inner")
        .filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.month().alias("ay"))
        .group_by("city", "ay")
        .agg(pl.col("amount").sum().alias("gelir"))
    )


def polars_pipe():
    long = polars_plan().collect()
    # pivot LazyFrame-də yoxdur, ona görə collect-dən sonra eager edilir
    return (
        long.pivot(on="ay", index="city", values="gelir")
        .select("city", *[str(m) for m in range(1, 13)])
        .sort("city")
    )


def bench(fn, n=3):
    times = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t)
    return times


if __name__ == "__main__":
    print("== Polars explain(optimized=True) ==")
    plan = polars_plan().explain(optimized=True)
    print(plan)
    with open("polars_explain.txt", "w", encoding="utf-8") as f:
        f.write(plan)

    pd_piv = pandas_pipe()
    pl_long = polars_plan().collect()
    pl_d = {(r[0], r[1]): round(r[2], 2) for r in pl_long.iter_rows()}
    pd_d = {(c, int(m)): v for (c, m), v in pd_piv.stack().items()}
    same_keys = pl_d.keys() == pd_d.keys()
    max_diff = max(abs(pl_d[k] - pd_d[k]) for k in pd_d) if same_keys else None
    print("\n== Polars pivot ==")
    print(polars_pipe())
    print("\nEyni şəhər-ay cütləri:", same_keys, "| ən böyük fərq:", max_diff)

    t_pd = bench(pandas_pipe)
    t_pl = bench(polars_pipe)
    print("\npandas  3 ölçmə (san):", [round(x, 3) for x in t_pd], "-> median", round(statistics.median(t_pd), 3))
    print("Polars  3 ölçmə (san):", [round(x, 3) for x in t_pl], "-> median", round(statistics.median(t_pl), 3))
    print("Sürət fərqi (pandas/Polars): %.1fx" % (statistics.median(t_pd) / statistics.median(t_pl)))