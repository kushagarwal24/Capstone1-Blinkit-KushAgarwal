"""D3: reusable pipeline that cleans, checks and summarizes one raw orders file."""
import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"
SLA_MINUTES = 10


def clean(raw, stores):
    """Remove duplicates and test records, and take city and cluster from the store list."""
    orders = raw.drop_duplicates()
    orders = orders[orders["customer_id"] != "test_01"]
    return orders.drop(columns="city").merge(stores, on="store_id", how="left", validate="many_to_one")


def check(raw, clean):
    """Print the reconciliation from raw rows to delivered orders."""
    duplicates = raw.duplicated().sum()
    counts = {
        "Raw rows": len(raw),
        "Exact duplicates removed": duplicates,
        "Test records removed": len(raw) - duplicates - len(clean),
        "Clean rows": len(clean),
        "Cancelled": (clean["status"] == "cancelled").sum(),
        "Delivered": (clean["status"] == "delivered").sum(),
    }
    print("Reconciliation")
    for name, count in counts.items():
        print(f"  {name:<26}{count:>7}")


def summarize(clean):
    """Print overall compliance, compliance by city and the worst cluster."""
    delivered = clean[clean["status"] == "delivered"]
    on_time = delivered["delivery_minutes"] <= SLA_MINUTES
    by_city = on_time.groupby(delivered["city"]).mean() * 100
    by_cluster = on_time.groupby(delivered["cluster"]).mean() * 100
    print(f"Overall compliance: {on_time.mean() * 100:.2f}%")
    for city, value in by_city.items():
        print(f"  {city}: {value:.2f}%")
    print(f"Worst cluster: {by_cluster.idxmin()} ({by_cluster.min():.2f}%)")


def main():
    """Run clean, check and summarize on the raw file."""
    raw = pd.read_csv(RAW_FILE)
    orders = clean(raw, pd.read_csv(STORES_FILE))
    check(raw, orders)
    summarize(orders)


if __name__ == "__main__":
    main()