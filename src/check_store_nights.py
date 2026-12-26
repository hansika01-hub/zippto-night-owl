
import duckdb

# Connect to DuckDB
con = duckdb.connect()

# Run the cleaning SQL
with open("sql/01_clean.sql", "r") as file:
    con.execute(file.read())

# Check store-night orders by city
query = """
SELECT
    city,
    COUNT(*) AS store_nights,
    SUM(n) AS total_night_orders,
    ROUND(AVG(n), 2) AS avg_orders_per_store_night,
    MIN(n) AS min_orders,
    MAX(n) AS max_orders
FROM store_nights
GROUP BY city
ORDER BY city;
"""

result = con.execute(query).df()
print(result.to_string(index=False))

con.close()


import duckdb

con = duckdb.connect()

with open("sql/01_clean.sql", "r") as file:
    con.execute(file.read())

query = """
SELECT
    COUNT(*) AS post_launch_orders,
    SUM(CASE WHEN night THEN 1 ELSE 0 END) AS night_orders,
    SUM(CASE WHEN NOT night THEN 1 ELSE 0 END) AS day_orders
FROM orders
WHERE post = TRUE;
"""

print(con.execute(query).df().to_string(index=False))

con.close()
