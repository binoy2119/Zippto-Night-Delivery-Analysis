-- Q01 Delivered, all weeks
select count(*) delivered from fact;
-- Q02 Net GMV in INR
select rank() over(order by sum(net_gmv) desc) as position,city,sum(net_gmv) net_inr from post group by city order by position;
-- Q03 Night share
select countif(band='Night') nights,count(*) orders,100.0*nights/orders pct from post;
-- Q04 Gross AOV and net alternative
select band,avg(gmv) aov,avg(net_gmv) net_aov from post group by band order by band desc;
-- Q05 On time
select band,100*avg(on_time::int) pct from post group by band order by band desc;
-- Q06 Contribution including every store night
select band,avg(cm) cm_per_order,sum(cm) contribution from post group by band order by band desc;
-- Q07 Lowest night contribution
select city,avg(cm) cm_per_order from night group by city order by 2 limit 1;
-- Q08 Repeat
select countif(nights>=2) repeaters,countif(nights>0) buyers,100.0*repeaters/buyers pct from users;
-- Q09 Refunds by value
select band,100*sum(refunded)/sum(gmv) pct from post group by band order by band desc;
-- Q10 All event copies and delivered-only alternative
select (select count(*) from raw)-(select count(*) from events) removed,
(select count(*) from raw where status='DELIVERED' and not is_test)-(select count(*) from fact) delivered_only;
-- Q11 Raw UTC
select count(*) utc_rows from raw where ends_with(created_at,'Z');
-- Q12 Include all assigned users
select avg(nights) filter(experiment_group='free_delivery') as waived,avg(nights) filter(experiment_group='control') as paid,100*(waived/paid-1) lift_pct from users;
