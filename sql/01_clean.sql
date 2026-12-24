CREATE TABLE raw AS SELECT * FROM read_csv('data/orders.csv.gz', header=true, types={'created_at':'VARCHAR'});
-- UTC rows end in Z: shift +5:30 to IST
CREATE TABLE typed AS SELECT * EXCLUDE (city, created_at),
  CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP)
  + CASE WHEN created_at LIKE '%Z' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ts
FROM raw;
-- one row per order_id + status
CREATE TABLE dedup AS SELECT * FROM typed
QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY source_system)=1;
-- city comes from the store master, which removes spelling variants
CREATE TABLE clean AS SELECT d.*, s.city, s.night_enabled FROM dedup d
JOIN read_csv('data/stores.csv') s USING (store_id) WHERE NOT d.is_test;
CREATE TABLE refunds AS SELECT replace(order_id,'-R','') AS order_id, sum(-gmv) AS refund
FROM clean WHERE status='REFUNDED' GROUP BY 1;
CREATE TABLE base AS SELECT c.order_id,c.customer_id,c.store_id,c.city,c.ts,c.gmv,c.discount,c.delivery_fee,
  c.promised_minutes,c.delivered_minutes,c.night_enabled, coalesce(r.refund,0) AS refund,
  hour(c.ts)<4 AS night, c.ts>=TIMESTAMP '2026-09-28' AS post, e.experiment_group AS grp,
  h.rider_cost_per_order AS rider
FROM clean c LEFT JOIN refunds r USING(order_id)
LEFT JOIN read_csv('data/experiment_assignment.csv') e USING(customer_id)
LEFT JOIN read_csv('data/cost_rider_by_hour.csv') h ON h.hour=hour(c.ts)
WHERE c.status='DELIVERED';
-- every night-enabled store x every night since launch, including empty ones
CREATE TABLE store_nights AS
SELECT s.store_id, s.city, d::DATE AS night_date, count(b.order_id) AS n
FROM read_csv('data/stores.csv') s
CROSS JOIN range(TIMESTAMP '2026-09-28', (SELECT date_trunc('day',max(ts))+INTERVAL 1 DAY FROM base), INTERVAL 1 DAY) t(d)
LEFT JOIN base b ON b.store_id=s.store_id AND b.night AND b.ts::DATE=d::DATE
WHERE s.night_enabled GROUP BY ALL;
CREATE TABLE orders AS SELECT b.*, coalesce(2300.0/sn.n,0) AS store_cost,
  0.22*(gmv-discount)+delivery_fee AS net_rev,
  0.22*(gmv-discount)+delivery_fee-rider-7-coalesce(2300.0/sn.n,0) AS cm
FROM base b LEFT JOIN store_nights sn ON b.night AND b.post AND sn.store_id=b.store_id AND sn.night_date=b.ts::DATE;
CREATE VIEW empty_cost AS SELECT city, night_date, 2300.0 AS cost FROM store_nights WHERE n=0;
