import duckdb, pandas as pd
c=duckdb.connect(); c.execute(open('sql/01_clean.sql').read())
q=lambda s:c.sql(s).df()
def md(d): return '\n'.join(['| '+' | '.join(map(str,d.columns))+' |','|'+'---|'*len(d.columns)]+['| '+' | '.join(f'{v:.2f}' if isinstance(v,float) else str(v) for v in r)+' |' for r in d.astype(object).values])
steps=pd.DataFrame([(n,q(f'select count(*) from {t}').iat[0,0]) for n,t in [('Raw','raw'),('After UTC to IST (no rows removed)','typed'),('After removing duplicates','dedup'),('After removing test orders and fixing city','clean'),('Delivered only','orders')]],columns=['Step','Rows'])
cities=q("select r.city as raw_city, s.city as clean_city, count(*) as raw_rows from raw r join read_csv('data/stores.csv') s using(store_id) group by 1,2 order by 2,3 desc")
checks=q("""select
 (select count(*) from raw where delivered_minutes is null and status='DELIVERED') delivered_missing_minutes,
 (select count(*) from clean where status<>'REFUNDED' and gmv<=0) nonpositive_gmv,
 (select count(*) from refunds r anti join orders o using(order_id)) orphan_refunds,
 (select count(*) from orders where night and post and not night_enabled) night_orders_non_night_store,
 (select count(*) from orders where night and not post) night_orders_before_launch,
 (select count(*) from orders where grp is null) orders_without_group""").T.reset_index()
checks.columns=['Check','Rows']
band="case when hour(ts)<4 then '1 Night 00-04' when hour(ts)<12 then '2 04-12' when hour(ts)<17 then '3 12-17' when hour(ts)<22 then '4 17-22' else '5 22-24' end"
m2=q(f"select {band} as hour_band, city, count(*) as orders, avg(gmv) as gmv, avg(net_rev) as net_revenue, avg(rider) as rider, 7.0 as packaging, avg(store_cost) as store, avg(cm) as margin from orders where post group by 1,2 order by 1,2")
m2.to_csv('margin_by_band_city.csv',index=False)
open('AUDIT.md','w').write('\n\n'.join(['# Data quality audit (M1)','## Row counts before and after',md(steps),'## City spellings',md(cities),'## Other checks',md(checks),'# Unit economics by hour band and city, since launch (M2)','Per-order averages in ₹. Margin = net revenue − rider − packaging − store.',md(m2)]))
print(checks.to_string(index=False)); print(m2.pivot(index='hour_band',columns='city',values='margin').round(1))
# robustness: experiment lift adjusted for tenure, pre orders, city
import numpy as np
u=pd.read_csv('data/experiment_assignment.csv').merge(pd.read_csv('data/customers.csv'),on='customer_id')
o=q('select customer_id,post,night from orders')
u['y']=u.customer_id.map(o[o.post&o.night].customer_id.value_counts()).fillna(0)
u['pre']=u.customer_id.map(o[~o.post].customer_id.value_counts()).fillna(0)
X=pd.get_dummies(u.city,drop_first=True).astype(float); X['t']=(u.experiment_group=='free_delivery')*1.0; X['pre']=u.pre
X['ten']=(pd.Timestamp('2026-09-28')-pd.to_datetime(u.signup_date)).dt.days; X.insert(0,'c',1.0)
b=np.linalg.lstsq(X.values,u.y.values,rcond=None)[0]; print('adjusted effect',b[list(X.columns).index('t')])
