import streamlit as st, pandas as pd
st.set_page_config(page_title='Zippto Night Owl', layout='wide')
@st.cache_data
def load():
    d=pd.read_parquet('data/clean_orders.parquet')
    d['week']=(d.ts.dt.normalize()-pd.Timestamp('2026-08-03')).dt.days//7+1
    d['band']=pd.cut(d.ts.dt.hour,[-1,3,11,16,21,23],labels=['00-04 Night','04-12','12-17','17-22','22-24']).astype(str)
    d['on_time']=d.delivered_minutes<=d.promised_minutes
    return d
d=load(); st.title('Zippto Night Owl')
for col,label in [('city','City'),('band','Hour band (IST)'),('week','Week'),('grp','Experiment group')]:
    pick=st.sidebar.multiselect(label,sorted(d[col].dropna().unique()))
    if pick: d=d[d[col].isin(pick)]
if d.empty: st.warning('No orders match these filters.'); st.stop()
def kpis(x):
    n=x.groupby('customer_id').size()
    return {'Orders':len(x),'GMV':x.gmv.sum(),'AOV':x.gmv.mean(),'Margin/order':x.cm.mean(),'Repeat %':100*(n>=2).mean(),'On-time %':100*x.on_time.mean()}
for box,(k,v) in zip(st.columns(6),kpis(d).items()):
    box.metric(k,f'{v:,.0f}' if k in ('Orders','GMV') else f'{v:,.1f}')
st.caption('Margin = 22% of (GMV − discount) + delivery fee − rider − packaging − night store cost. Refunds are not deducted. Repeat % = customers with 2+ orders within the current filters. Store cost applies from 28 Sep.')
wk=pd.DataFrame({w:kpis(g) for w,g in d.groupby('week')}).T
metric=st.selectbox('Weekly trend',list(wk.columns)); st.line_chart(wk[metric])
st.subheader('Drill-down')
level=st.selectbox('Break down by',['city','band','grp','week','store_id'])
st.dataframe(pd.DataFrame({k:kpis(g) for k,g in d.groupby(level)}).T.round(1))
city=st.selectbox('City',sorted(d.city.unique())); c=d[d.city==city]
store=st.selectbox('Store',sorted(c.store_id.unique()))
st.dataframe(c[c.store_id==store].sort_values('ts',ascending=False).head(500)[['order_id','ts','gmv','discount','delivery_fee','cm','on_time']])
