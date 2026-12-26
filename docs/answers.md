# Answer table
## Q1
```
 delivered_orders
           316981
```
```sql
SELECT count(*) AS delivered_orders FROM orders;
```
## Q2
```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```
```sql
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE post GROUP BY city ORDER BY 2 DESC;
```
## Q3
```
 night_share_pct
           16.89
```
```sql
SELECT round(100*avg(night::INT),3) AS night_share_pct FROM orders WHERE post;
```
## Q4
```
 night    aov
 False 575.30
  True 475.08
```
```sql
SELECT night, round(avg(gmv),2) AS aov FROM orders WHERE post GROUP BY night;
```
## Q5
```
 night  on_time_pct
 False       66.584
  True       80.312
```
```sql
SELECT night, round(100*avg((delivered_minutes<=promised_minutes)::INT),3) AS on_time_pct FROM orders WHERE post GROUP BY night;
```
## Q6
```
 night  cm_per_order
 False        97.174
  True       -21.522
```
```sql
SELECT night, round((sum(cm) - CASE WHEN night THEN (SELECT coalesce(sum(cost),0) FROM empty_cost) ELSE 0 END)/count(*),3) AS cm_per_order FROM orders WHERE post GROUP BY night;
```
## Q7
```
     city  night_cm_per_order
Hyderabad             -52.143
 Gurugram             -50.655
   Mumbai              -9.408
Bengaluru              -1.769
```
```sql
WITH e AS (SELECT city, sum(cost) c FROM empty_cost GROUP BY city)
SELECT o.city, round((sum(cm)-coalesce(any_value(e.c),0))/count(*),3) AS night_cm_per_order FROM orders o LEFT JOIN e USING(city) WHERE post AND night GROUP BY o.city ORDER BY 2;
```
## Q8
```
 night_repeat_pct
           85.716
```
```sql
SELECT round(100*avg((n>=2)::INT),3) AS night_repeat_pct FROM (SELECT customer_id, count(*) n FROM orders WHERE post AND night GROUP BY 1);
```
## Q9
```
 night  refund_rate_pct
 False            1.810
  True            2.719
```
```sql
SELECT night, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE post GROUP BY night;
```
## Q10
```
 duplicates_removed
               3702
```
```sql
SELECT (SELECT count(*) FROM typed)-(SELECT count(*) FROM dedup) AS duplicates_removed;
```
## Q11
```
 raw_utc_rows
       102224
```
```sql
SELECT count(*) AS raw_utc_rows FROM raw WHERE created_at LIKE '%Z';
```
## Q12
```
            g  per_user  lift_pct
      control   0.65013     0.000
free_delivery   0.74671    14.855
```
```sql
WITH u AS (
    SELECT experiment_group AS g, count(*) AS users
    FROM read_csv('data/experiment_assignment.csv')
    GROUP BY 1
),
n AS (
    SELECT grp AS g, count(*) AS orders
    FROM orders
    WHERE post AND night
    GROUP BY 1
),
r AS (
    SELECT u.g,
           coalesce(n.orders, 0) / u.users::DOUBLE AS per_user
    FROM u
    LEFT JOIN n USING(g)
)
SELECT
    g,
    round(per_user, 5) AS per_user,
    round(
        100 * (
            per_user /
            (SELECT per_user FROM r WHERE g = 'control') - 1
        ), 3
    ) AS lift_pct
FROM r;
```