# Zippto Night Owl: report

## CFO memo

**Decision: Do not expand or continue night operations in their current form. Stop free night delivery and give night service six weeks to reach break-even store by store. Close night shifts at stores that fail to meet the target.**

Since launch (28 September to 22 November 2026):

1. **Night operations are losing money.** Contribution per order is −₹21.5 at night compared with +₹97.2 during the day. The total night contribution loss is approximately ₹6.3 lakh. Before store cost, a night order earns ₹48.7. A store needs approximately 47 orders per night to break even, while the current average is about 33. Hyderabad (−₹52.1 per order) and Gurugram (−₹50.7 per order) have the weakest night economics.

2. **Free delivery increases night-order frequency, but the increase fades and does not improve profitability.** Night orders per assigned customer increased by 14.9% (+0.097 orders per customer; 95% CI: 0.067 to 0.126). However, the weekly lift declined from 36.6% in week 1 to approximately zero in week 8. Night conversion did not increase significantly. Although GMV per assigned customer increased by ₹73.97 (95% CI: ₹35.99 to ₹111.95), total contribution per assigned customer decreased by ₹14.16 (95% CI: −₹20.39 to −₹7.93).

3. **There is no clear evidence of a day-time habit improvement.** Night users' day orders per week remained approximately flat before and after launch (0.432 before and 0.430 after). This is an observational comparison, not proof of a causal effect. Free delivery also did not significantly change day orders in the experiment.

**Risks**
- The experiment covers only eight weeks; long-term retention effects are not measured.
- Charging ₹25 to everyone may reduce demand. The control group still had negative average night contribution per order, so ending free delivery alone may not make night operations profitable.
- Closing stores may cause some customers to be lost.
- Deducting refunds from margin makes night economics worse (approximately −₹24 to −₹34 per order, depending on the refund treatment).

## Data quality (M1)
| Issue | Rows | Fix |
|---|---|---|
| Duplicate order_id + status | 3,702 | Kept one (340,249 → 336,547) |
| Test orders (after dedup) | 900 (917 raw) | Removed (→ 335,647) |
| City spelling variants (raw) | 102,359 | City taken from store master |
| UTC timestamps (legacy POS, raw) | 102,224 | +5:30 to IST |
| Refunds as negative rows | 10,005 | Summed by order_id, attributed to the original order |
| Cancelled orders | 8,661 | Excluded |

Delivered orders after cleaning: 316,981.


## Experiment readout (M4): Free delivery vs control

### 1. Experiment setup

The experiment compared customers assigned to free night delivery with customers in the control group.

- Free-delivery group: 21,098 customers.
- Control group: 20,902 customers.
- Observation period: eight weeks after launch.
- Analysis unit: assigned customer.
- Customers with no orders were retained with zero outcomes for customer-level comparisons.

### 2. Randomisation checks

| Check | Result | p-value |
|---|---|---:|
| Pre-period orders | Difference: -0.0065 | 0.8257 |
| Pre-period GMV | Difference: -₹11.13 | 0.5337 |
| Customer tenure | Difference: -2.95 days | 0.0088 |
| City distribution | Chi-square: 2.4062, df = 3 | 0.4925 |

Pre-period orders, GMV and city distribution show no statistically significant imbalance. Customer tenure differs by approximately three days and is statistically significant. This is a small difference, but it is disclosed as a limitation.

### 3. Treatment effects

Results below compare average outcomes per assigned customer, except where explicitly labelled as converter-only.

| Metric | Free delivery | Control | Difference |
|---|---:|---:|---:|
| Night conversion | 21.53% | 21.18% | +0.35 pp |
| Night orders per assigned user | 0.7467 | 0.6501 | +0.0966 |
| Day orders per assigned user | 3.4539 | 3.4213 | +0.0326 |
| GMV per assigned user | ₹2,346.43 | ₹2,272.46 | +₹73.97 |
| Night contribution per assigned user | -₹24.58 | -₹5.41 | -₹19.17 |
| Total contribution per assigned user | ₹311.97 | ₹326.13 | -₹14.16 |

### 4. Statistical significance and confidence intervals

| Metric | Difference | 95% CI | p-value |
|---|---:|---:|---:|
| Night conversion | +0.00353 | [-0.00431, 0.01137] | 0.3773 |
| Night orders/user | +0.09658 | [0.06696, 0.12619] | <0.001 |
| Day orders/user | +0.03263 | [-0.02598, 0.09124] | 0.2752 |
| GMV/user | +₹73.97 | [₹35.99, ₹111.95] | 0.000135 |
| Night contribution/user | -₹19.17 | [-₹20.50, -₹17.84] | <0.001 |
| Total contribution/user | -₹14.16 | [-₹20.39, -₹7.93] | <0.001 |

Free delivery significantly increased night-order frequency and GMV per assigned customer. However, the increase in GMV did not translate into higher contribution margin.

Night conversion and daytime order differences were not statistically significant.

### 5. AOV and converter-level analysis

Among customers who placed at least one night order:

| Metric | Free delivery | Control | Difference |
|---|---:|---:|---:|
| Night orders per converter | 3.469 | 3.070 | +0.398 |
| Night AOV | ₹473.89 | ₹474.34 | -₹0.45 |
| Contribution per night order | -₹33.00 | -₹8.33 | -₹24.68 |

AOV did not change significantly (p = 0.8845; 95% CI: -₹6.45 to ₹5.56).

These converter-only comparisons are descriptive, not causal, because becoming a night-order customer happens after treatment assignment. The all-assigned-user GMV and contribution results are the primary customer-level comparisons.

### 6. Novelty effect over eight weeks

Weekly relative lift in night orders per assigned customer was calculated for the free-delivery group against control.

A customer-level bootstrap with 1,000 resamples was used to calculate the weekly 95% confidence intervals.

| Week | Lift | Bootstrap 95% CI |
|---:|---:|---:|
| 1 | 36.57% | 27.94% to 46.37% |
| 2 | 27.19% | 17.97% to 37.87% |
| 3 | 12.05% | 4.23% to 20.98% |
| 4 | 14.42% | 6.23% to 23.41% |
| 5 | 10.19% | 2.02% to 18.78% |
| 6 | 12.51% | 4.95% to 21.09% |
| 7 | 7.47% | -1.31% to 15.77% |
| 8 | -0.03% | -7.07% to 7.29% |

The treatment lift declined from 36.57% in week 1 to approximately zero in week 8. The confidence intervals include zero in weeks 7 and 8.

This is consistent with a possible novelty effect, although the analysis cannot prove novelty is the only reason for the decline.

### 7. Interpretation and limitations

- Free delivery increased night-order frequency and GMV per assigned user.
- It reduced contribution margin per assigned user.
- Night conversion did not show a statistically significant increase.
- The AOV comparison among converters is descriptive because it conditions on a post-treatment outcome.
- Customer tenure showed a small pre-experiment imbalance.
- Main outcome confidence intervals use a normal approximation; weekly relative-lift intervals use bootstrap resampling.
- p-values are not adjusted for multiple comparisons.
- The eight-week observation period is insufficient to establish long-term customer retention or habit formation.

### 8. M4 conclusion

Free night delivery generated additional night demand and GMV, but the additional demand did not improve profitability. The contribution margin per assigned customer declined, and the treatment lift weakened substantially over the eight-week period.

The results do not support expanding free night delivery as a permanent blanket offer under the current cost structure.

## Dashboard (M5)

### Dashboard overview

A Streamlit dashboard was developed to monitor Zippto Night Owl's order performance, revenue, customer behaviour and contribution margin across the 16-week dataset.

### Key performance indicators

The dashboard displays six KPIs:

1. **Orders:** Total number of delivered orders in the selected data.
2. **GMV:** Total gross merchandise value.
3. **AOV:** Average GMV per order.
4. **Contribution margin per order:** Average contribution margin after rider cost, packaging and allocated night store cost. Refunds are not deducted.
5. **Repeat rate:** Percentage of customers with at least two orders in the selected data.
6. **On-time delivery:** Percentage of orders delivered within or before the promised time.

### Filters

Users can filter dashboard results by:

- City
- Hour band (IST)
- Week
- Experiment group (free delivery or control)

All KPI cards, weekly trends and drill-down results update according to the selected filters.

### Weekly trends

The dashboard provides weekly trend graphs for all six KPIs: orders, GMV, AOV, contribution margin per order, repeat rate and on-time delivery.

The reporting period contains 16 weeks, beginning on 3 August 2026. Week 9 begins on 28 September 2026, the night-service launch date.

### Drill-down analysis

Two levels of drill-down are available:

1. **Summary drill-down:** Metrics can be grouped by city, hour band, experiment group, week or store ID.
2. **Order-level drill-down:** Users select a city and store to inspect individual orders, including order ID, timestamp, GMV, discount, delivery fee, contribution margin and on-time status.

The order-level table displays up to 500 recent orders for the selected store.

### Validation

The dashboard was opened and manually tested.

- All six KPI cards displayed values.
- City, hour-band, week and experiment-group filters updated the results.
- Weekly trend graphs displayed the selected metric.
- Summary drill-down displayed the selected grouping.
- Store selection displayed individual order records.
- The overall delivered-order count matched the cleaned dataset: 316,981 orders.


## Bonus
## Bonus Features

### 1. Daytime behaviour of night users

Daytime ordering behaviour was compared between customers who ordered at night and customers who never ordered at night.

| Customer group | Before launch: day orders/week | After launch: day orders/week |
|---|---:|---:|
| Never-night users | 0.425 | 0.430 |
| Night users | 0.432 | 0.430 |

Daytime ordering among night users remained almost unchanged after the launch. There is no clear evidence of an increase in daytime ordering.

This is an observational comparison and does not establish a causal effect.

### 2. Four-week night demand forecast

A four-week forecast was generated for night orders.

- Forecast demand: approximately 3,630 orders per week.
- Backtesting period: 14 days.
- Backtest MAPE: approximately 2.9%.
- Forecast output: `forecast.csv`.

The forecast assumes no major changes in pricing, store operations or service availability.

### 3. Ask the Data chatbot

A Streamlit-based natural-language data chatbot was developed using the Google Gemini API and DuckDB.

Users can ask questions about the cleaned Zippto order dataset in natural language. Gemini generates a SQL query, DuckDB executes it against the cleaned orders table, and the application displays the query results and generated SQL.

**Technologies used:**
- Streamlit for the user interface.
- Google Gemini API for natural-language understanding and SQL generation.
- DuckDB for querying the cleaned Parquet dataset.
- Python for application logic.

**Validation tests performed:**

1. Asked which city had the most night orders since launch. Result: Bengaluru.
2. Asked for average night contribution margin per order. Result matched the analysis (approximately -₹21.52).
3. Compared night orders by experiment group. Results: free delivery 15,754 and control 13,589.
4. Compared day and night on-time delivery percentages. Results were checked against the main analysis.

The chatbot successfully generated SQL and retrieved results from the cleaned dataset.

**Limitations:** The chatbot depends on API availability and free-tier usage quotas. Generated SQL is restricted to SELECT statements, and external file access is disabled after the trusted dataset is loaded. Results should still be checked against the main analysis for important business decisions.

