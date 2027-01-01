"""A2, A3, B1 to B5, D2 and E3: run the SQL files and the pandas analysis, and print every figure."""
import glob
import sqlite3

import numpy as np
import pandas as pd

CLEAN_PATH = "orders_clean.csv"
RAW_PATH = "orders_raw.csv"
SLA_MINUTES = 10
ICE_CREAM = "Ice Cream & Frozen"
GROCERY = "Grocery & Staples"


def show(title, table):
    """Print a title and a table."""
    print(f"\n{title}")
    print(table.to_string(index=False))


def load_delivered(orders):
    """Return the delivered orders with late flag, week and day-part columns."""
    data = orders[orders["status"] == "delivered"].copy()
    ordered_at = pd.to_datetime(data["order_ts"])
    data["late"] = data["delivery_minutes"] > SLA_MINUTES
    data["week"] = (ordered_at - pd.Timestamp("2026-11-02")).dt.days // 7 + 1
    data["day_part"] = pd.cut(ordered_at.dt.hour, [6, 10, 14, 18, 21, 23],
                              labels=["Morning", "Midday", "Afternoon", "Evening", "Night"]).astype(str)
    data["city_category"] = data["city"] + " x " + data["category"]
    return data


def run_sql_files(orders):
    """A3, B1, B2, E3: load the clean orders into SQLite and run every file in sql/."""
    con = sqlite3.connect(":memory:")
    orders.to_sql("orders_clean", con, index=False)
    for path in sorted(glob.glob("sql/*.sql")):
        with open(path, encoding="utf-8") as file:
            query = file.read()
        show(query.splitlines()[0].removeprefix("-- "), pd.read_sql_query(query, con))
    con.close()


def compliance_table(data, columns):
    """Return orders, late orders and compliance for each group."""
    table = data.groupby(columns)["late"].agg(orders="size", late_orders="sum").reset_index()
    table["compliance_pct"] = (100 - 100 * table["late_orders"] / table["orders"]).round(2)
    return table


def boundary_check(data):
    """A2: compare the <= 10 rule with the < 10 rule."""
    minutes = data["delivery_minutes"]
    show("A2: compliance with <= 10 and with < 10", pd.DataFrame({
        "rule": ["<= 10", "< 10"],
        "on_time_orders": [(minutes <= SLA_MINUTES).sum(), (minutes < SLA_MINUTES).sum()],
        "compliance_pct": [round((minutes <= SLA_MINUTES).mean() * 100, 2),
                           round((minutes < SLA_MINUTES).mean() * 100, 2)],
    }))
    print("Orders at exactly 10.0 minutes:", (minutes == SLA_MINUTES).sum())


def category_checks(data):
    """B3: compliance by category, then the two weakest split by city and by Evening."""
    table = compliance_table(data, "category").sort_values("compliance_pct")
    show("B3: compliance by category", table)
    period = np.where(data["day_part"] == "Evening", "Evening", "Other hours")
    data = data.assign(period=period)
    weakest = table["category"].head(2).tolist()
    data["group"] = data["category"].where(data["category"].isin(weakest), "All other categories")
    for column in ["city", "period"]:
        pivot = 100 - 100 * data.pivot_table(index="group", columns=column, values="late")
        show(f"B3: compliance (%) of the two weakest categories by {column}", pivot.round(2).reset_index())
    share = (data["period"] == "Evening").groupby(data["group"]).mean() * 100
    show("B3: share of orders placed in the Evening (%)", share.round(2).rename("evening_pct").reset_index())


def excess_late(data):
    """B4: excess late orders of every segment, and the three largest, one per family."""
    overall_rate = data["late"].mean()
    print(f"\nB4: overall late rate = {overall_rate * 100:.2f}%")
    largest = []
    for family in ["day_part", "cluster", "city_category"]:
        table = compliance_table(data, family).rename(columns={family: "segment"})
        table["excess_late"] = (table["late_orders"] - table["orders"] * overall_rate).round(1)
        table = table.sort_values("excess_late", ascending=False)
        show(f"B4: excess late orders by {family}", table)
        largest.append(table.head(1).assign(family=family))
    top = pd.concat(largest).sort_values("excess_late", ascending=False)
    top.insert(0, "rank", range(1, len(top) + 1))
    show("B4: top 3 bottleneck patterns", top)


def gap_interval(name, segment, comparison):
    """B5: gap in mean minutes with its 95% confidence interval."""
    gap = segment.mean() - comparison.mean()
    error = np.sqrt(segment.var() / len(segment) + comparison.var() / len(comparison))
    lower, upper = gap - 1.96 * error, gap + 1.96 * error
    return {"comparison": name, "mean_segment": round(segment.mean(), 2),
            "mean_comparison": round(comparison.mean(), 2), "gap": round(gap, 2),
            "ci_lower": round(lower, 2), "ci_upper": round(upper, 2),
            "includes_zero": "yes" if lower <= 0 <= upper else "no"}


def evidence_check(data):
    """B5: intervals for the three patterns and for Ice Cream & Frozen against Grocery & Staples."""
    minutes = data["delivery_minutes"]
    evening = data["day_part"] == "Evening"
    whitefield = data["cluster"] == "Whitefield"
    mumbai = data["city"] == "Mumbai"
    produce = data["category"] == "Fruits & Vegetables"
    ice_cream, grocery = data["category"] == ICE_CREAM, data["category"] == GROCERY
    show("B5: 95% confidence intervals, in minutes", pd.DataFrame([
        gap_interval("Evening vs other day-parts", minutes[evening], minutes[~evening]),
        gap_interval("Whitefield vs other clusters", minutes[whitefield], minutes[~whitefield]),
        gap_interval("Mumbai Fruits & Vegetables vs other Mumbai categories",
                     minutes[mumbai & produce], minutes[mumbai & ~produce]),
        gap_interval("Ice Cream vs Grocery, all hours", minutes[ice_cream], minutes[grocery]),
        gap_interval("Ice Cream vs Grocery, outside Evening",
                     minutes[ice_cream & ~evening], minutes[grocery & ~evening]),
    ]))


def draft_audit_facts(orders, data):
    """D2: print the figures that test the supplied AI draft."""
    raw = pd.read_csv(RAW_PATH)
    raw_delivered = raw[raw["status"] == "delivered"]
    weekly = compliance_table(data, "week")["compliance_pct"]
    print("\nD2: figures for the audit of the AI draft")
    print("1. raw rows:", len(raw), "| real orders:", orders["order_id"].nunique())
    print("2. raw rows spelled exactly 'Mumbai' and delivered:", (raw_delivered["city"] == "Mumbai").sum(),
          "| Mumbai delivered orders:", (data["city"] == "Mumbai").sum())
    print("3. columns in the raw file:", ", ".join(raw.columns))
    print(f"4. mean minutes: {data['delivery_minutes'].mean():.2f} | late orders: {data['late'].sum()}"
          f" ({data['late'].mean() * 100:.2f}%)")
    print("5. customers with a 1.0-minute delivery in the raw file:",
          raw.loc[raw["delivery_minutes"] == 1.0, "customer_id"].unique().tolist(),
          "| fastest real delivery:", data["delivery_minutes"].min())
    print(f"6. week 1: {weekly.iloc[0]}% | week 4: {weekly.iloc[-1]}% | "
          f"fall: {weekly.iloc[0] - weekly.iloc[-1]:.2f} points")
    print("7. columns with 'rider' in the name:", [name for name in raw.columns if "rider" in name])
    pivot = 100 - 100 * data.pivot_table(index="cluster", columns="week", values="late")
    show("D2: 8. compliance (%) by cluster and week", pivot.round(2).reset_index())


def main():
    """Run the whole analysis on the clean orders."""
    orders = pd.read_csv(CLEAN_PATH)
    data = load_delivered(orders)
    boundary_check(data)
    run_sql_files(orders)
    show("A3: overall compliance in pandas", compliance_table(data.assign(scope="overall"), "scope"))
    show("A3: compliance by city in pandas", compliance_table(data, "city"))
    category_checks(data)
    excess_late(data)
    evidence_check(data)
    draft_audit_facts(orders, data)


if __name__ == "__main__":
    main()