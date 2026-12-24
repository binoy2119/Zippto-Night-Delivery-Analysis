from pathlib import Path
import duckdb, pandas as pd, re, os
from profile_data import profile

os.chdir(Path(__file__).resolve().parent)
out = Path("output")
out.mkdir(exist_ok=True)
profile()
c = duckdb.connect()
c.execute(Path("sql/build.sql").read_text())


def df(q):
    return c.sql(q).df()


def scalar(q):
    return c.execute("select " + q).fetchall()[0][0]


def save(name, q):
    a = df(q)
    a.to_csv(out / (name + ".csv"), index=False)
    return a


checks = {
    "event conflicts": "count(*)-count(distinct order_id) from events",
    "unique deliveries": "count(*)-count(distinct order_id) from fact",
    "delivery coverage": "(select count(*) from live where status='DELIVERED')-(select count(*) from fact)",
    "prelaunch night": "count(*) from fact where band='Night' and wk<=0",
    "dates": "count(distinct dt)-112 from fact",
    "out of range": "count(*) from fact where wk not between -7 and 8",
    "refund match": """count(*) from refunds r left join deliveries d on original_id=order_id
where d.order_id is null or posted<ts or refund<=0 or refund>gmv or r.customer_id<>d.customer_id or r.store_id<>d.store_id""",
    "refund value": "(select sum(refund) from refunds)-(select sum(refunded) from fact)",
    "status rules": """count(*) from events where (status='REFUNDED')<>(gmv<0) or (status='REFUNDED')<>ends_with(order_id,'-R') or (status='DELIVERED')<>(delivered_minutes is not null) or is_test<>(customer_id='C_TEST_QA') or status not in ('REFUNDED','CANCELLED','DELIVERED')""",
    "customer keys": "abs(count(*)-42000)+abs(count(distinct customer_id)-42000)+countif(assigned_at<>date '2026-09-28') from people",
    "store keys": "abs(count(*)-28)+abs(count(distinct store_id)-28) from stores",
    "rider keys": "abs(count(*)-240)+abs(count(distinct rider_id)-240) from riders",
    "hour lookup": "abs(count(*)-24)+abs(count(distinct hour)-24)+countif(hour not between 0 and 23) from rates",
    "dimension checks": """count(*) from live d left join people p using(customer_id) left join riders r using(rider_id) left join stores s using(store_id)
where p.city is distinct from d.city or r.city is distinct from d.city or s.city is distinct from d.city or d.ts::date<p.signup_date""",
    "financial completeness": "count(*) from fact where cm is null or discount>gmv or discount<0 or delivery_fee<0 or delivered_minutes<=0",
    "fee compliance": "count(*) from fact where delivery_fee<>if(band='Day',15,if(experiment_group='control',25,0))",
    "calendar coverage": "(select count(*) from calendar)-56*(select count(*) from stores where night_enabled)",
    "store budgets": """count(*) from (select store_id,dt,sum(occupied_cost) spent from night group by all) full join calendar using(store_id,dt)
where budget is null or abs(coalesce(spent,0)-if(n>0,budget,0))>0.0001""",
    "total allocation": "round((select sum(occupied_cost+idle_cost) from fact)-(select sum(budget) from calendar),4)",
}
for k, q in checks.items():
    v = scalar(q)
    if v != 0:
        raise ValueError(f"{k} failed: {v}")
pd.DataFrame(checks.items(), columns=["zero_error_check", "expression"]).assign(
    result=0
).to_csv(out / "checks.csv", index=False)
save("calendar", "from calendar order by city,store_id,dt")
save(
    "city_map",
    "select spelling,city,count(*) n from norm group by all order by city,spelling",
)
save(
    "duplicates",
    """select status,is_test,count(*) raw_rows,count(distinct order_id) kept,raw_rows-kept copies from raw group by all""",
)
save(
    "refund_audit",
    """select count(*) matched,countif(refund=gmv) full_returns,countif(posted::date<>dt) moved_date,countif((hour(posted)<4)<>(hr<4)) moved_band,countif(posted::date>'2026-11-22') late_posts,countif(posted>='2026-09-28' and wk<=0) crossed_launch,sum(refund) amount from refunds join deliveries on order_id=original_id""",
)
save(
    "diagnostics",
    """select countif(spelling<>city) renamed,countif(ts::date<>created_at::timestamp::date) changed_date,countif((hour(ts)<4)<>(hour(created_at::timestamp)<4)) changed_band from (select created_at,city spelling,case when ends_with(created_at,'Z') then created_at::timestamp+interval 330 minute else created_at::timestamp end ts,store_id from raw) t join stores using(store_id)""",
)
steps = ["raw", "norm", "events", "live", "live where status<>'CANCELLED'", "fact"]
counts = [scalar("count(*) from " + s) for s in steps]
pd.DataFrame(
    dict(
        stage=[
            "Raw",
            "Normalize",
            "Deduplicate",
            "Drop QA",
            "Drop cancelled",
            "Fold refunds",
        ],
        before=counts[:1] + counts[:-1],
        after=counts,
    )
).assign(removed=lambda a: a.before - a.after).to_csv(
    out / "waterfall.csv", index=False
)
answers = []
for i, s in enumerate(
    Path("sql/answers.sql").read_text().strip().rstrip(";").split(";"), 1
):
    a = save(f"Q{i:02}", s)
    print(i, a.to_string(index=False))
    answers.append(
        f"## {s.strip().splitlines()[0][3:]}\n\n```\n{a.to_string(index=False)}\n```\n\n```sql\n{s.strip()};\n```"
    )
(out / "answers.md").write_text("\n\n".join(answers))
save("economics", Path("sql/economics.sql").read_text())
save(
    "hourly",
    "select city,hr,band,count(*) orders,avg(cm) cm_order,sum(cm) contribution from post group by all order by 1,2",
)
c.execute(
    "copy (select order_id,customer_id,store_id,ts,dt,hr,wk,city,band,experiment_group,gmv,net_gmv,refunded,cm,on_time from post order by dt,city) to 'output/dashboard.parquet' (format parquet)"
)
from study import study

study(df, out)
save(
    "paid_scenario",
    """with b as (select city,count(*) population,avg(nights) filter(experiment_group='control') paid_rate,avg(vcm) filter(experiment_group='control') paid_vcm from users group by city),
t as (select city,sum(budget) fixed from calendar group by city)
select *,paid_rate*population expected_orders,paid_vcm*population-fixed expected_cm,(paid_vcm*population-fixed)/(paid_rate*population) cm_order from b join t using(city) order by city""",
)
save(
    "service",
    """select band,promised_minutes,count(*) orders,avg(on_time::int)*100 promised_pct,avg((delivered_minutes<=10)::int)*100 ten_pct from post group by grouping sets ((band,promised_minutes),(band)) order by 1,2""",
)
save(
    "raw_audit",
    """select count(*)- (select count(*) from (select distinct * from raw)) exact_copies,countif(is_test) qa,countif(delivered_minutes is null) missing_minutes,countif(promo_code is null) missing_promo,countif(promo_code is null and discount<>0) missing_discount_code,countif(ends_with(created_at,'Z')<>(source_system='legacy_pos')) source_mismatch from raw""",
)
