import re

import pandas as pd


CITIES = ["Bengaluru", "Mumbai", "Hyderabad", "Gurugram"]
GROUPS = ["free_delivery", "control"]
HOUR_BANDS = ["00-02", "02-04", "06-12", "12-18", "18-24"]


def _format_rupees(value, signed=False):
    value = float(value)
    if signed:
        sign = "+" if value >= 0 else "−"
        return f"{sign}₹{abs(value):,.2f}"
    return f"₹{value:,.2f}"


def _value(row, question):
    order_count = float(row["orders"])
    if re.search(r"refund", question):
        return f"{100 * row['refunded'] / row['gmv']:.2f}% refunded" if row["gmv"] else "—"
    if re.search(r"on.?time", question):
        return f"{100 * row['on_time_orders'] / order_count:.2f}% on time" if order_count else "—"
    if re.search(r"repeat", question):
        return f"{100 * row['repeat_rate']:.2f}% repeat"
    if re.search(r"aov|basket", question):
        return f"{_format_rupees(row['gmv'] / order_count)} gross AOV" if order_count else "—"
    if re.search(r"total margin", question):
        return f"{_format_rupees(row['cm_sum'])} contribution"
    if re.search(r"margin|profit", question):
        return f"{_format_rupees(row['cm_sum'] / order_count, signed=True)} contribution/order" if order_count else "—"
    if re.search(r"net gmv", question):
        return f"{_format_rupees(row['net_gmv'])} net GMV"
    if re.search(r"\bgmv\b", question):
        return f"{_format_rupees(row['gmv'])} GMV"
    if re.search(r"orders|deliveries", question):
        return f"{order_count:,.0f} orders"
    return None


def _current_scope(filters, question):
    city = filters["city"]
    group = filters["group"]
    week = filters["week"]
    hour_filter = filters["hour_filter"]

    mentioned_city = next((name for name in CITIES if name.lower() in question), None)
    if mentioned_city:
        if city != "All" and city != mentioned_city:
            return None
        city = mentioned_city

    mentioned_group = None
    if re.search(r"\bfree\b", question):
        mentioned_group = "free_delivery"
    elif re.search(r"\bcontrol\b", question):
        mentioned_group = "control"
    if mentioned_group:
        if group != "All" and group != mentioned_group:
            return None
        group = mentioned_group

    mentioned_weeks = [
        str(int(value))
        for value in re.findall(r"\bw(?:eek)?\s*(\d+)", question)
    ]
    if mentioned_weeks:
        if week != "All" and str(week) not in mentioned_weeks:
            return None
        week = mentioned_weeks[0]

    mentioned_period = None
    if "night" in question and "day" not in question:
        mentioned_period = "Night"
    elif "day" in question and "night" not in question:
        mentioned_period = "Day"
    if mentioned_period:
        if hour_filter != "All" and hour_filter not in (
            ["00-02", "02-04"] if mentioned_period == "Night" else HOUR_BANDS[2:]
        ):
            return None
        hour_filter = mentioned_period

    return {
        "city": city,
        "week": str(week),
        "experiment_group": group,
        "hour_filter": hour_filter,
    }


def ask(question, filter_summary, store_daily, filters):
    normalized = question.lower()
    if any(term in normalized for term in ["forecast", "lift", "why"]):
        return "This lookup covers observed deliveries only. See the Experiment tab for published effects and confidence intervals."

    scope = _current_scope(filters, normalized)
    if scope is None:
        return "No matching deliveries inside the current filters."

    key = next(
        (
            field
            for term, field in [
                ("city", "city"),
                ("week", "week"),
                ("band", "hour_filter"),
                ("hour", "hour_filter"),
                ("group", "experiment_group"),
                ("store", "store_id"),
            ]
            if f"by {term}" in normalized
        ),
        None,
    )
    if key == "store_id":
        if re.search(r"repeat", normalized):
            return "Repeat rates are available for the current filter and published dimensions, not individual stores."
        rows = store_daily
        if scope["city"] != "All":
            rows = rows[rows["city"] == scope["city"]]
        if scope["week"] != "All":
            rows = rows[rows["wk"] == int(scope["week"])]
        if scope["experiment_group"] != "All":
            rows = rows[rows["experiment_group"] == scope["experiment_group"]]
        if scope["hour_filter"] == "Night":
            rows = rows[rows["hour_band"].isin(["00-02", "02-04"])]
        elif scope["hour_filter"] == "Day":
            rows = rows[rows["hour_band"].isin(HOUR_BANDS[2:])]
        elif scope["hour_filter"] != "All":
            rows = rows[rows["hour_band"] == scope["hour_filter"]]
        if rows.empty:
            return "No matching store-day aggregates are available."
        metric = _value(
            {
                "orders": rows["orders"].sum(),
                "gmv": rows["gmv"].sum(),
                "net_gmv": rows["net_gmv"].sum(),
                "refunded": rows["refunded"].sum(),
                "on_time_orders": rows["on_time_orders"].sum(),
                "repeat_rate": 0,
                "cm_sum": rows["cm_sum"].sum(),
            },
            normalized,
        )
        if metric is None:
            return "Try asking for orders, GMV, AOV, on-time rate or margin by store."
        grouped = rows.groupby("store_id", as_index=False).agg(
            orders=("orders", "sum"),
            gmv=("gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            refunded=("refunded", "sum"),
            cm_sum=("cm_sum", "sum"),
            on_time_orders=("on_time_orders", "sum"),
        )
        answers = []
        for row in grouped.to_dict(orient="records"):
            row["repeat_rate"] = 0
            value = _value(row, normalized)
            if value is not None:
                answers.append(f"{row['store_id']} · {value}")
        return "  \n".join(answers) if answers else "No matching store-day aggregates are available."

    if key == "city":
        options = CITIES if scope["city"] == "All" else [scope["city"]]
    elif key == "week":
        options = (
            sorted(
                (value for value in filter_summary["week"].unique() if value != "All"),
                key=lambda value: int(value),
            )
            if scope["week"] == "All"
            else [scope["week"]]
        )
    elif key == "experiment_group":
        options = GROUPS if scope["experiment_group"] == "All" else [scope["experiment_group"]]
    elif key == "hour_filter":
        if scope["hour_filter"] == "Night":
            options = ["00-02", "02-04"]
        elif scope["hour_filter"] == "Day":
            options = HOUR_BANDS[2:]
        elif scope["hour_filter"] == "All":
            options = HOUR_BANDS
        else:
            options = [scope["hour_filter"]]
    else:
        options = [None]

    answers = []
    for option in options:
        selection = dict(scope)
        if key:
            selection[key] = option
        selected = filter_summary
        for field, value in selection.items():
            selected = selected[selected[field] == value]
        if selected.empty:
            continue
        row = selected.iloc[0]
        value = _value(row, normalized)
        if value is None:
            return "Try “night margin by city” or “free orders by week”."
        if key:
            label = {
                "experiment_group": {
                    "free_delivery": "Free delivery",
                    "control": "Control",
                }.get(option, option),
                "hour_filter": {
                    "00-02": "00:00–02:00",
                    "02-04": "02:00–04:00",
                    "06-12": "06:00–12:00",
                    "12-18": "12:00–18:00",
                    "18-24": "18:00–24:00",
                }.get(option, option),
            }.get(key, option)
            answers.append(f"{label} · {value}")
        else:
            return value
    return (
        "  \n".join(answers)
        if answers
        else "No matching deliveries inside the current filters, or the slice is suppressed below five customers."
    )
