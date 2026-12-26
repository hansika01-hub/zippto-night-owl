# Data quality audit (M1)

## Row counts before and after

| Step | Rows |
|---|---|
| Raw | 340249 |
| After UTC to IST (no rows removed) | 340249 |
| After removing duplicates | 336547 |
| After removing test orders and fixing city | 335647 |
| Delivered only | 316981 |

## City spellings

| raw_city | clean_city | raw_rows |
|---|---|---|
| Bengaluru | Bengaluru | 80300 |
| bengaluru  | Bengaluru | 11624 |
| Bangalore | Bengaluru | 11578 |
| BLR | Bengaluru | 11501 |
| Gurugram | Gurugram | 42640 |
| Gurgaon | Gurugram | 9228 |
| gurugram | Gurugram | 9088 |
| Hyderabad | Hyderabad | 42111 |
| hyderabad  | Hyderabad | 9041 |
| Hyd | Hyderabad | 9035 |
| Mumbai | Mumbai | 72839 |
| Bombay | Mumbai | 15687 |
| mumbai | Mumbai | 15577 |

## Other checks

| Check | Rows |
|---|---|
| delivered_missing_minutes | 0 |
| nonpositive_gmv | 0 |
| orphan_refunds | 0 |
| night_orders_non_night_store | 0 |
| night_orders_before_launch | 0 |
| orders_without_group | 0 |

# Unit economics by hour band and city, since launch (M2)

Per-order averages in ₹. Margin = net revenue − rider − packaging − store.

| hour_band | city | orders | gmv | net_revenue | rider | packaging | store | margin |
|---|---|---|---|---|---|---|---|---|
| 1 Night 00-04 | Bengaluru | 10070 | 477.32 | 114.39 | 58.00 | 7.00 | 51.16 | -1.77 |
| 1 Night 00-04 | Gurugram | 5239 | 471.39 | 112.68 | 58.00 | 7.00 | 98.34 | -50.65 |
| 1 Night 00-04 | Hyderabad | 5061 | 478.21 | 114.65 | 58.00 | 7.00 | 101.80 | -52.14 |
| 1 Night 00-04 | Mumbai | 8973 | 472.94 | 113.01 | 58.00 | 7.00 | 57.42 | -9.41 |
| 2 04-12 | Bengaluru | 10267 | 573.55 | 138.70 | 34.00 | 7.00 | 0.00 | 97.70 |
| 2 04-12 | Gurugram | 5413 | 575.99 | 139.12 | 34.00 | 7.00 | 0.00 | 98.12 |
| 2 04-12 | Hyderabad | 5523 | 570.68 | 137.94 | 34.00 | 7.00 | 0.00 | 96.94 |
| 2 04-12 | Mumbai | 9342 | 573.71 | 138.62 | 34.00 | 7.00 | 0.00 | 97.62 |
| 3 12-17 | Bengaluru | 13182 | 582.58 | 140.50 | 34.00 | 7.00 | 0.00 | 99.50 |
| 3 12-17 | Gurugram | 7121 | 581.65 | 140.33 | 34.00 | 7.00 | 0.00 | 99.33 |
| 3 12-17 | Hyderabad | 7035 | 575.41 | 139.11 | 34.00 | 7.00 | 0.00 | 98.11 |
| 3 12-17 | Mumbai | 12097 | 576.83 | 139.39 | 34.00 | 7.00 | 0.00 | 98.39 |
| 4 17-22 | Bengaluru | 20273 | 570.53 | 137.97 | 34.00 | 7.00 | 0.00 | 96.97 |
| 4 17-22 | Gurugram | 10625 | 575.86 | 139.04 | 34.00 | 7.00 | 0.00 | 98.04 |
| 4 17-22 | Hyderabad | 10467 | 575.75 | 138.99 | 34.00 | 7.00 | 0.00 | 97.99 |
| 4 17-22 | Mumbai | 18382 | 574.08 | 138.74 | 34.00 | 7.00 | 0.00 | 97.74 |
| 5 22-24 | Bengaluru | 4957 | 570.44 | 137.85 | 42.00 | 7.00 | 0.00 | 88.85 |
| 5 22-24 | Gurugram | 2611 | 575.90 | 139.26 | 42.00 | 7.00 | 0.00 | 90.26 |
| 5 22-24 | Hyderabad | 2556 | 581.59 | 140.37 | 42.00 | 7.00 | 0.00 | 91.37 |
| 5 22-24 | Mumbai | 4532 | 577.30 | 139.41 | 42.00 | 7.00 | 0.00 | 90.41 |

## M2 conclusion

Night delivery is contribution-margin negative in all four cities.

| Metric | Contribution margin/order |
|---|---:|
| Night | -₹21.52 |
| Day | +₹97.17 |

Hyderabad (-₹52.14) and Gurugram (-₹50.65) have the largest night losses.

The main operational concern is low night order density, which increases the allocated fixed store cost per order. Higher night rider costs also contribute to the negative margin.

All 20 city-hour-band combinations were calculated. The 173,726 post-launch delivered orders in the margin output were independently verified against DuckDB.