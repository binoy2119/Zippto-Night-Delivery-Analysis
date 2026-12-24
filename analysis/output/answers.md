## Q01 Delivered, all weeks

```
 delivered
    316981
```

```sql
-- Q01 Delivered, all weeks
select count(*) delivered from fact;
```

## Q02 Net GMV in INR

```
 position      city     net_inr
        1 Bengaluru 32123771.74
        2    Mumbai 29164027.49
        3  Gurugram 17017372.66
        4 Hyderabad 16815852.52
```

```sql
-- Q02 Net GMV in INR
select rank() over(order by sum(net_gmv) desc) as position,city,sum(net_gmv) net_inr from post group by city order by position;
```

## Q03 Night share

```
 nights  orders       pct
29343.0  173726 16.890391
```

```sql
-- Q03 Night share
select countif(band='Night') nights,count(*) orders,100.0*nights/orders pct from post;
```

## Q04 Gross AOV and net alternative

```
 band        aov    net_aov
Night 475.075972 462.159833
  Day 575.300771 564.885537
```

```sql
-- Q04 Gross AOV and net alternative
select band,avg(gmv) aov,avg(net_gmv) net_aov from post group by band order by band desc;
```

## Q05 On time

```
 band       pct
Night 80.312170
  Day 66.584016
```

```sql
-- Q05 On time
select band,100*avg(on_time::int) pct from post group by band order by band desc;
```

## Q06 Contribution including every store night

```
 band  cm_per_order  contribution
Night    -24.363325 -7.148931e+05
  Day     94.882926  1.369948e+07
```

```sql
-- Q06 Contribution including every store night
select band,avg(cm) cm_per_order,sum(cm) contribution from post group by band order by band desc;
```

## Q07 Lowest night contribution

```
     city  cm_per_order
Hyderabad    -54.673072
```

```sql
-- Q07 Lowest night contribution
select city,avg(cm) cm_per_order from night group by city order by 2 limit 1;
```

## Q08 Repeat

```
 repeaters  buyers       pct
    7687.0  8968.0 85.715879
```

```sql
-- Q08 Repeat
select countif(nights>=2) repeaters,countif(nights>0) buyers,100.0*repeaters/buyers pct from users;
```

## Q09 Refunds by value

```
 band      pct
Night 2.718752
  Day 1.810398
```

```sql
-- Q09 Refunds by value
select band,100*sum(refunded)/sum(gmv) pct from post group by band order by band desc;
```

## Q10 All event copies and delivered-only alternative

```
 removed  delivered_only
    3702            3461
```

```sql
-- Q10 All event copies and delivered-only alternative
select (select count(*) from raw)-(select count(*) from events) removed,
(select count(*) from raw where status='DELIVERED' and not is_test)-(select count(*) from fact) delivered_only;
```

## Q11 Raw UTC

```
 utc_rows
   102224
```

```sql
-- Q11 Raw UTC
select count(*) utc_rows from raw where ends_with(created_at,'Z');
```

## Q12 Include all assigned users

```
  waived     paid  lift_pct
0.746706 0.650129 14.854998
```

```sql
-- Q12 Include all assigned users
select avg(nights) filter(experiment_group='free_delivery') as waived,avg(nights) filter(experiment_group='control') as paid,100*(waived/paid-1) lift_pct from users;
```