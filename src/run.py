import duckdb, re
c=duckdb.connect(); c.execute(open('sql/01_clean.sql').read())
out=['# Answer table']
for block in re.split(r'(?=^-- Q)',open('sql/02_questions.sql').read(),flags=re.M):
    if block.strip():
        label,q=block.split('\n',1)
        out+=[f'## {label[3:]}','```',c.sql(q).df().to_string(index=False),'```','```sql',q.strip(),'```']
open('answers.md','w').write('\n'.join(out))
c.execute("COPY orders TO 'data/clean_orders.parquet'"); c.execute("COPY (SELECT * FROM empty_cost) TO 'data/empty_nights.csv'")
print('\n'.join(x for x in out if not x.startswith(('```','SELECT','WITH','n AS','r AS'))))
for t in ['raw','dedup','clean','orders']: print(t,c.sql(f'select count(*) from {t}').fetchall()[0][0])
print(c.sql("select count(*) total,count(*) filter(where is_test) test from dedup").df(), c.sql('select status,count(*) from clean group by 1').df())
print(c.sql("select count(*) filter(where n=0) empty,count(*) from store_nights").df())
print(c.sql("select night,sum(net_rev)/count(*) rev,avg(discount) d,avg(delivery_fee) fee,avg(rider) rider,avg(store_cost) store,sum(cm) cm,sum(cm-refund)/count(*) cm_after_refund,sum(cm-0.22*refund)/count(*) cm_margin_refund from orders where post group by 1").df().T)
