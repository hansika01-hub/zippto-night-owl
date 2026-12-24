-- Q1
SELECT count(*) AS delivered_orders FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE post GROUP BY city ORDER BY 2 DESC;
-- Q3
SELECT round(100*avg(night::INT),3) AS night_share_pct FROM orders WHERE post;
-- Q4
SELECT night, round(avg(gmv),2) AS aov FROM orders WHERE post GROUP BY night;
-- Q5
SELECT night, round(100*avg((delivered_minutes<=promised_minutes)::INT),3) AS on_time_pct FROM orders WHERE post GROUP BY night;
-- Q6
SELECT night, round((sum(cm) - CASE WHEN night THEN (SELECT coalesce(sum(cost),0) FROM empty_cost) ELSE 0 END)/count(*),3) AS cm_per_order FROM orders WHERE post GROUP BY night;
-- Q7
WITH e AS (SELECT city, sum(cost) c FROM empty_cost GROUP BY city)
SELECT o.city, round((sum(cm)-coalesce(any_value(e.c),0))/count(*),3) AS night_cm_per_order FROM orders o LEFT JOIN e USING(city) WHERE post AND night GROUP BY o.city ORDER BY 2;
-- Q8
SELECT round(100*avg((n>=2)::INT),3) AS night_repeat_pct FROM (SELECT customer_id, count(*) n FROM orders WHERE post AND night GROUP BY 1);
-- Q9
SELECT night, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE post GROUP BY night;
-- Q10
SELECT (SELECT count(*) FROM typed)-(SELECT count(*) FROM dedup) AS duplicates_removed;
-- Q11
SELECT count(*) AS raw_utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
WITH u AS (SELECT experiment_group g, count(*) users FROM read_csv('data/experiment_assignment.csv') GROUP BY 1),
n AS (SELECT grp g, count(*) orders FROM orders WHERE post AND night GROUP BY 1),
r AS (SELECT g, orders/users::DOUBLE AS per_user FROM u JOIN n USING(g))
SELECT g, round(per_user,5) per_user, round(100*(per_user/(SELECT per_user FROM r WHERE g='control')-1),3) AS lift_pct FROM r;
