import itertools
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "streamlit_data"
MIN_CUSTOMERS_PER_CELL = 5
CITIES = ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
HOUR_BANDS = ["00-02", "02-04", "06-12", "12-18", "18-24"]
GROUPS = ["free_delivery", "control"]


def hour_band_for(hour):
    if hour < 2:
        return "00-02"
    if hour < 4:
        return "02-04"
    if 4 <= hour < 6:
        return "04-06"
    if hour < 12:
        return "06-12"
    if hour < 18:
        return "12-18"
    if hour < 24:
        return "18-24"
    return None


def write_csv(frame, name):
    frame.to_csv(OUTPUT / name, index=False, float_format="%.8f")


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    source_path = ROOT / "output" / "dashboard.parquet"
    customer_path = ROOT / "data" / "customers.csv"
    assignment_path = ROOT / "data" / "experiment_assignment.csv"
    cost_path = ROOT / "data" / "cost_sheet.json"
    for path in [source_path, customer_path, assignment_path, cost_path]:
        if not path.is_file():
            raise FileNotFoundError(f"Required local source file is missing: {path.relative_to(ROOT)}")

    orders = pd.read_parquet(source_path)
    for column in ["hr", "wk", "gmv", "net_gmv", "refunded", "cm", "on_time"]:
        orders[column] = pd.to_numeric(orders[column], errors="coerce")
    orders["dt"] = pd.to_datetime(orders["dt"]).dt.strftime("%Y-%m-%d")
    orders["hour_band"] = orders["hr"].map(hour_band_for)
    with cost_path.open(encoding="utf-8") as source:
        gross_margin = float(json.load(source)["gross_margin_on_goods"])
    orders["tower_cm"] = orders["cm"] + orders["refunded"].fillna(0) * gross_margin

    dimensions = ["city", "wk", "hour_band", "experiment_group"]
    grouped = orders.groupby(dimensions, dropna=False, as_index=False).agg(
        orders=("order_id", "size"),
        gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        refunded=("refunded", "sum"),
        cm_sum=("cm", "sum"),
        on_time_orders=("on_time", "sum"),
        tower_cm_sum=("tower_cm", "sum"),
        customers=("customer_id", "nunique"),
    )
    if grouped["customers"].min() < MIN_CUSTOMERS_PER_CELL:
        raise ValueError(
            "An order-metric cell falls below the minimum customer threshold; "
            "review the aggregation dimensions before exporting."
        )
    order_metrics = grouped.drop(columns="customers")
    order_metrics["wk"] = order_metrics["wk"].astype(int)
    write_csv(order_metrics, "order_metrics.csv")

    week_values = sorted(int(value) for value in orders["wk"].dropna().unique())
    hour_filters = ["All", "Night", "Day", *HOUR_BANDS]
    filter_rows = []
    suppressed_filter_cells = 0
    for city, week, group, hour_filter in itertools.product(
        ["All", *CITIES],
        ["All", *week_values],
        ["All", *GROUPS],
        hour_filters,
    ):
        scope = orders
        if city != "All":
            scope = scope[scope["city"] == city]
        if week != "All":
            scope = scope[scope["wk"] == week]
        if group != "All":
            scope = scope[scope["experiment_group"] == group]
        if hour_filter == "Night":
            scope = scope[scope["hr"] < 4]
        elif hour_filter == "Day":
            scope = scope[scope["hr"] >= 6]
        elif hour_filter != "All":
            scope = scope[scope["hour_band"] == hour_filter]

        if scope.empty:
            continue
        customer_orders = scope.groupby("customer_id").size()
        customers = len(customer_orders)
        if customers < MIN_CUSTOMERS_PER_CELL:
            suppressed_filter_cells += 1
            continue
        filter_rows.append(
            {
                "city": city,
                "week": str(week),
                "experiment_group": group,
                "hour_filter": hour_filter,
                "orders": len(scope),
                "gmv": scope["gmv"].sum(),
                "net_gmv": scope["net_gmv"].sum(),
                "refunded": scope["refunded"].sum(),
                "cm_sum": scope["cm"].sum(),
                "on_time_orders": int(scope["on_time"].sum()),
                "repeat_rate": customer_orders.ge(2).mean(),
            }
        )
    write_csv(pd.DataFrame(filter_rows), "filter_summary.csv")

    store_dimensions = [
        "city",
        "store_id",
        "dt",
        "wk",
        "hour_band",
        "experiment_group",
    ]
    store_daily = orders.groupby(store_dimensions, dropna=False, as_index=False).agg(
        orders=("order_id", "size"),
        gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        refunded=("refunded", "sum"),
        cm_sum=("cm", "sum"),
        on_time_orders=("on_time", "sum"),
        customers=("customer_id", "nunique"),
    )
    suppressed_store_day_cells = int(
        (store_daily["customers"] < MIN_CUSTOMERS_PER_CELL).sum()
    )
    store_daily = store_daily[
        store_daily["customers"] >= MIN_CUSTOMERS_PER_CELL
    ].drop(columns="customers")
    store_daily["wk"] = store_daily["wk"].astype(int)
    write_csv(store_daily, "store_daily.csv")

    customers = pd.read_csv(customer_path, usecols=["customer_id", "city"])
    assignment = pd.read_csv(
        assignment_path, usecols=["customer_id", "experiment_group"]
    )
    populations = (
        customers.merge(assignment, on="customer_id", validate="one_to_one")
        .groupby(["city", "experiment_group"], as_index=False)
        .size()
        .rename(columns={"size": "users"})
    )
    write_csv(populations, "assignment_populations.csv")

    for source_name, target_name in [
        ("weekly.csv", "experiment_weekly.csv"),
        ("effects.csv", "experiment_effects.csv"),
        ("lift.csv", "experiment_lift.csv"),
    ]:
        source_path = ROOT / "output" / source_name
        if not source_path.is_file():
            raise FileNotFoundError(f"Required published experiment readout is missing: {source_path.relative_to(ROOT)}")
        pd.read_csv(source_path).to_csv(OUTPUT / target_name, index=False)

    manifest = {
        "format_version": 1,
        "contains_direct_customer_or_order_identifiers": False,
        "small_cell_policy": (
            f"Filter summaries and store-day cells with fewer than "
            f"{MIN_CUSTOMERS_PER_CELL} distinct customers are omitted. "
            "The exporter fails if an order-metric cell falls below this threshold."
        ),
        "suppressed_filter_summaries": suppressed_filter_cells,
        "suppressed_store_day_cells": suppressed_store_day_cells,
        "privacy_note": (
            "This is an identifier-free aggregate export, not a formal "
            "differential-privacy guarantee."
        ),
        "files": [
            "assignment_populations.csv",
            "experiment_effects.csv",
            "experiment_lift.csv",
            "experiment_weekly.csv",
            "filter_summary.csv",
            "order_metrics.csv",
            "store_daily.csv",
        ],
    }
    (OUTPUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(
        "Exported aggregate-only Streamlit data: "
        f"{len(filter_rows):,} filter summaries, "
        f"{len(order_metrics):,} metric cells, "
        f"{len(store_daily):,} store-day cells."
    )
    print(
        f"Store-day cells suppressed below {MIN_CUSTOMERS_PER_CELL} "
        f"distinct customers: {suppressed_store_day_cells:,}."
    )


if __name__ == "__main__":
    main()
