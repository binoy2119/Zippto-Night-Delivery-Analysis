select coalesce(city,'All') city,band,count(*) orders,avg(gmv) aov,avg(refunded) refund,avg(discount) discount,avg(delivery_fee) fee,avg(revenue) revenue,avg(rider) rider,avg(pack) packaging,avg(variable_cm) before_store,avg(occupied_cost+idle_cost) store_cost,avg(cm) cm_order,sum(cm) cm_total,
avg(cm+gross_margin_on_goods*refunded) cm_ignore_refunds,
avg(cm-(1-gross_margin_on_goods)*refunded) cm_full_refund_charge,
avg(cm+if(band='Night' and experiment_group='free_delivery',25,0)) same_volume_paid,
count(*)/nullif(count(distinct (store_id,dt)),0) density,
avg(occupied_cost+idle_cost)*count(*)/nullif(avg(variable_cm),0)/count(distinct (store_id,dt)) break_even_density
from post cross join costs group by grouping sets ((city,band),(band)) order by band desc,city
