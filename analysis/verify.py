"""Independent pandas cross-check using store master and aggregate budget."""

import pandas as pd, numpy as np, json

d = pd.read_csv("data/orders.csv")
d["ist"] = pd.to_datetime(
    d.created_at.str.replace("Z", "", regex=False), format="mixed"
) + pd.to_timedelta(d.created_at.str.endswith("Z").astype(int) * 330, unit="m")
s = pd.read_csv("data/stores.csv").set_index("store_id")
d.city = d.store_id.map(s.city)
d = d.drop_duplicates("order_id")
r = d[d.status == "REFUNDED"].set_index("order_id").gmv
d = d[(d.status == "DELIVERED") & ~d.is_test].copy()


def q(i):
    return pd.read_csv(f"output/Q{i:02}.csv")


assert len(d) == q(1).iloc[0, 0]
d["net"] = d.gmv + (d.order_id + "-R").map(r).fillna(0)
d = d[d.ist >= "2026-09-28"].copy()
np.testing.assert_allclose(
    d.groupby("city").net.sum().sort_values(ascending=False), q(2).net_inr
)
h = d.ist.dt.hour
n = h < 4
k = json.load(open("data/cost_sheet.json"))
v = (
    (d.net - d.discount) * k["gross_margin_on_goods"]
    + d.delivery_fee
    - h.map(
        pd.read_csv("data/cost_rider_by_hour.csv")
        .set_index("hour")
        .rider_cost_per_order
    )
    - k["packaging_cost_per_order"]
)
fixed = (
    s.night_enabled.sum()
    * d.ist.dt.date.nunique()
    * k["night_store_cost_per_store_per_night_inr"]
)
np.testing.assert_allclose(
    [v[n].sum() - fixed, v[~n].sum()], q(6).contribution, rtol=0, atol=0.005
)
a = pd.read_csv("data/experiment_assignment.csv")
freq = (
    a.customer_id.map(d[n].customer_id.value_counts())
    .fillna(0)
    .groupby(a.experiment_group)
    .mean()
)
np.testing.assert_allclose(freq.values, q(12)[["paid", "waived"]].values[0])
print("Independent delivery, net GMV, contribution and ITT checks passed.")
