# Zippto Night Owl: report

## CFO memo
**Decision: do not expand or keep nights as they run today. Stop free night delivery, and give night service 6 weeks to break even store by store, closing the night shift where it does not.**

Since launch (28 Sep to 22 Nov 2026):

1. **Nights lose money.** Contribution per order is −₹21.5 at night and +₹97.2 by day (total night loss about ₹6.3 lakh). Before store cost a night order earns ₹48.7, so a store needs about 47 orders a night to break even; the average is about 33. Hyderabad (−₹52.1) and Gurugram (−₹50.7) are worst.
2. **Free delivery buys orders at a loss, and the effect fades. Repeat rate alone does not show profit.** Night orders per assigned user rose 14.9% (+0.097, 95% CI 0.067 to 0.126), but the lift fell from 37% in week 1 to no detectable lift in week 8 (−0.03%, 95% CI −7.5% to 7.4%). Night conversion did not change significantly. Total contribution per user fell ₹14.2 (CI ₹7.9 to ₹20.4).
3. **No detectable day-time habit.** Night users' day orders per week were flat (0.43 before and after), as were other customers' (observational comparison). Free delivery did not significantly change day orders.

**Risks**
- Eight weeks is short; long-term retention effects are not measured.
- Charging ₹25 to everyone may reduce demand. The paying group still lost about ₹8 per order (per-customer average), so ending free delivery is not enough on its own.
- Closing stores may lose some customers altogether.
- Deducting refunds from margin makes nights worse (−₹24 to −₹34 per order, depending on whether only margin or the full refund is lost).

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

## Experiment notes (M4)
- Groups: 21,098 free, 20,902 control. City mix, pre-period orders and GMV are balanced. Signup tenure differs by 3 days (p = 0.009): small, but disclosed.
- Adjusting for city, tenure and pre-launch orders leaves the night-order effect at +0.097.
- AOV did not change (−₹0.4, CI −6.4 to 5.6). Night margin per user fell ₹19.2.
- Frequency and margin per order compare only customers who ordered at night, which is selected after treatment, so treat them as descriptive.
- p-values are not adjusted for multiple tests.

- Hour band by city margin and the full audit are in AUDIT.md.

## Bonus
- Day behaviour of night users: flat (observational, not causal).
- Forecast: about 3,630 night orders a week for 4 weeks (14-day backtest error 2.9% MAPE). See forecast.csv. It assumes no price or store changes.

## AI judgment (M7)
- AI (Claude) profiled the data and wrote the cleaning SQL, analysis, dashboard and this draft.
- One error seen: its script used a DuckDB method (`fetchone`) that the installed version no longer has; running it showed the failure.
- Cross-check run by AI: a second pandas script (verify.py) reproduced all 12 answers. It shares the same definitions.
- My checks: _to be filled in by me, with what I actually verified._
