"""A1: clean the raw orders and save orders_clean.csv."""
import pandas as pd

RAW_PATH = "orders_raw.csv"
STORES_PATH = "dark_stores.csv"
CLEAN_PATH = "orders_clean.csv"
TEST_CUSTOMER = "test_01"


def main():
    """Apply the three cleaning steps, save the clean file and print the reconciliation."""
    raw = pd.read_csv(RAW_PATH)
    stores = pd.read_csv(STORES_PATH)

    # Step 1: remove exact duplicate rows
    unique = raw.drop_duplicates()

    # Step 2: remove the test records
    real = unique[unique["customer_id"] != TEST_CUSTOMER]

    # Step 3: take city and cluster from the store list, so each city has one spelling
    clean = real.drop(columns="city").merge(stores, on="store_id", how="left", validate="many_to_one")
    clean.to_csv(CLEAN_PATH, index=False)

    reconciliation = pd.DataFrame(
        [
            ("Raw rows", len(raw)),
            ("Exact duplicates removed", len(raw) - len(unique)),
            ("Test records removed", len(unique) - len(real)),
            ("Clean rows", len(clean)),
            ("Cancelled", (clean["status"] == "cancelled").sum()),
            ("Delivered", (clean["status"] == "delivered").sum()),
        ],
        columns=["item", "rows"],
    )
    print("A1 reconciliation")
    print(reconciliation.to_string(index=False))
    print("City spellings before:", sorted(raw["city"].unique()))
    print("City spellings after:", sorted(clean["city"].unique()))


if __name__ == "__main__":
    main()