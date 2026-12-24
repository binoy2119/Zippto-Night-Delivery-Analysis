create table raw as select * from read_csv('data/orders.csv',types={'created_at':'VARCHAR','gmv':'DECIMAL(14,2)','discount':'DECIMAL(14,2)','delivery_fee':'DECIMAL(14,2)'});
create table stores as from 'data/stores.csv';
create table riders as from 'data/riders.csv';
create table people as from 'data/customers.csv' join 'data/experiment_assignment.csv' using(customer_id);
create table costs as from 'data/cost_sheet.json';
create table rates as from 'data/cost_rider_by_hour.csv';
create table norm as
select * exclude(city,created_at,source_system),
case when ends_with(created_at,'Z') then cast(created_at as timestamptz) at time zone 'Asia/Kolkata' else created_at::timestamp end as ts,
case when lower(trim(city)) in ('bengaluru','bangalore','blr') then 'Bengaluru'
when lower(trim(city)) in ('mumbai','bombay') then 'Mumbai'
when lower(trim(city)) in ('gurgaon','gurugram') then 'Gurugram'
when lower(trim(city)) in ('hyd','hyderabad') then 'Hyderabad' else error('Unknown city') end city,
city as spelling from raw;
-- DISTINCT keeps conflicting versions visible to the uniqueness test.
create table events as select distinct * exclude(spelling) from norm;
create table live as from events where not is_test;
create table refunds as select left(order_id,-2) original_id, -gmv refund,ts posted, customer_id,store_id from live where status='REFUNDED';
create table deliveries as
select o.*,coalesce(r.refund,0) refunded,gmv-refunded net_gmv,
ts::date dt,hour(ts) hr,if(hr<4,'Night','Day') band,
1+floor(date_diff('day',date '2026-09-28',dt)/7)::int wk,
delivered_minutes<=promised_minutes on_time
from live o left join refunds r on o.order_id=r.original_id where status='DELIVERED';
create table calendar as
select s.store_id,s.city,t::date dt,count(d.order_id) n,
any_value(night_store_cost_per_store_per_night_inr) budget
from stores s cross join costs cross join generate_series(date '2026-09-28',date '2026-11-22',interval 1 day) g(t)
left join deliveries d on d.store_id=s.store_id and d.dt=t and d.band='Night'
where s.night_enabled group by all;
-- Pool empty store nights only within their city and date.
create table pool as select city,dt,sum(if(n=0,budget,0)) idle,sum(n) units from calendar group by all;
create table fact as
select d.*,p.experiment_group, gross_margin_on_goods*(net_gmv-discount)+delivery_fee revenue,
rider_cost_per_order rider, packaging_cost_per_order pack,
if(band='Night',budget/n,0) occupied_cost,
if(band='Night',idle/units,0) idle_cost,
revenue-rider-pack variable_cm,variable_cm-occupied_cost-idle_cost cm
from deliveries d join people p using(customer_id)
join rates on d.hr=rates.hour cross join costs
left join calendar c on d.store_id=c.store_id and d.dt=c.dt
left join pool b on d.city=b.city and d.dt=b.dt;
create view post as from fact where wk>0;
create view night as from post where band='Night';
create table users as
select p.customer_id,p.city,p.experiment_group,date_diff('day',signup_date,assigned_at) tenure,
count(order_id) filter(wk<=0) prior,
coalesce(sum(net_gmv) filter(wk<=0),0) prior_value,
count(order_id) filter(wk>0 and band='Day') days_n,
count(order_id) filter(band='Night') nights,
coalesce(sum(gmv) filter(band='Night'),0) gross,
coalesce(sum(net_gmv) filter(band='Night'),0) net,
coalesce(sum(cm) filter(band='Night'),0) margin,
coalesce(sum(variable_cm) filter(band='Night'),0) vcm,
coalesce(sum(cm) filter(wk>0),0) total_cm
from people p left join fact using(customer_id) group by all;
