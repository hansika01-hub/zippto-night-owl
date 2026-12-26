import streamlit as st, pandas as pd, plotly.express as px
st.set_page_config(page_title='Zippto Night Owl', page_icon='🦉', layout='wide')
NIGHT, DAY = '#6C4CF1', '#F5A524'
COLORS = {'Night': NIGHT, 'Day': DAY, 'free_delivery': '#12B5A5', 'control': '#8A8FA8'}
BANDS = ['00-04 Night', '04-12', '12-17', '17-22', '22-24']
st.markdown('''<style>
.hero{background:linear-gradient(120deg,#171347,#4B32B8);color:#fff;padding:1.4rem 1.8rem;border-radius:16px;margin-bottom:1rem}
.hero h1{color:#fff;margin:0;padding:0}.hero p{margin:.3rem 0 0;color:#FFD37A}
[data-testid="stMetric"]{background:rgba(108,76,241,.10);border-left:5px solid #6C4CF1;border-radius:10px;padding:.7rem .9rem}
</style>''', unsafe_allow_html=True)

@st.cache_data
def load():
    d = pd.read_parquet('data/clean_orders.parquet')
    d['week'] = (d.ts.dt.normalize() - pd.Timestamp('2026-08-03')).dt.days // 7 + 1
    d['band'] = pd.cut(d.ts.dt.hour, [-1, 3, 11, 16, 21, 23], labels=BANDS).astype(str)
    d['on_time'] = d.delivered_minutes <= d.promised_minutes
    d['time'] = d.night.map({True: 'Night', False: 'Day'})
    return d

d = load()
st.markdown('<div class="hero"><h1>🦉 Zippto Night Owl</h1><p>Is delivering from 12 AM to 4 AM worth it?</p></div>', unsafe_allow_html=True)
st.sidebar.header('Filters')
for col, label in [('city', 'City'), ('band', 'Hour band (IST)'), ('week', 'Week'), ('grp', 'Experiment group')]:
    pick = st.sidebar.multiselect(label, sorted(d[col].dropna().unique()))
    if pick: d = d[d[col].isin(pick)]
if d.empty:
    st.warning('No orders match these filters.'); st.stop()

def kpis(x):
    n = x.groupby('customer_id').size()
    return {'Orders': len(x), 'GMV': x.gmv.sum(), 'AOV': x.gmv.mean(), 'Margin/order': x.cm.mean(),
            'Repeat %': 100 * (n >= 2).mean(), 'On-time %': 100 * x.on_time.mean()}

def show(box, fig, title):
    fig.update_layout(title=title, margin=dict(l=10, r=10, t=50, b=10), legend_title_text='')
    box.plotly_chart(fig, use_container_width=True)

values = kpis(d)
boxes = st.columns(3) + st.columns(3)
for box, (k, v) in zip(boxes, values.items()):
    text = f'₹{v/1e7:,.2f} Cr' if k == 'GMV' else f'{v:,.0f}' if k == 'Orders' else f'₹{v:,.1f}' if k in ('AOV', 'Margin/order') else f'{v:,.1f}%'
    box.metric(k, text)

overview, trend, detail = st.tabs(['Overview', 'Weekly trend', 'Drill-down'])
with overview:
    post = d[d.post]
    if post.empty:
        st.info('Add weeks after the 28 Sep launch to compare night and day.')
    else:
        a, b = st.columns(2)
        m = post.groupby(['city', 'time'], as_index=False).cm.mean()
        show(a, px.bar(m, x='city', y='cm', color='time', barmode='group', color_discrete_map=COLORS,
                       labels={'cm': '₹ per order', 'city': ''}), 'Margin per order by city')
        share = post.time.value_counts().reset_index()
        show(b, px.pie(share, names='time', values='count', hole=.55, color='time', color_discrete_map=COLORS),
             'Night and day share of orders')
    a, b = st.columns(2)
    h = d.band.value_counts().reindex(BANDS).dropna().reset_index()
    show(a, px.bar(h, x='band', y='count', color_discrete_sequence=[NIGHT], labels={'band': '', 'count': 'Orders'}),
         'Orders by hour band')
    c = d.city.value_counts().reset_index()
    show(b, px.pie(c, names='city', values='count', hole=.55,
                   color_discrete_sequence=[NIGHT, DAY, '#12B5A5', '#EF5DA8']), 'Orders by city')

with trend:
    wk = pd.DataFrame({w: kpis(g) for w, g in d.groupby('week')}).T.rename_axis('Week').reset_index()
    metric = st.selectbox('Metric', list(values))
    show(st, px.line(wk, x='Week', y=metric, markers=True, color_discrete_sequence=[NIGHT]), f'{metric} by week')
    ex = d[d.post & d.night & d.grp.notna()]
    if not ex.empty:
        g = ex.groupby(['week', 'grp'], as_index=False).size()
        show(st, px.bar(g, x='week', y='size', color='grp', barmode='group', color_discrete_map=COLORS,
                        labels={'size': 'Night orders', 'week': 'Week'}), 'Night orders by experiment group')

with detail:
    level = st.selectbox('Break down by', ['city', 'band', 'grp', 'week', 'store_id'])
    st.dataframe(pd.DataFrame({k: kpis(g) for k, g in d.groupby(level)}).T.round(1), use_container_width=True)
    city = st.selectbox('City', sorted(d.city.unique())); c = d[d.city == city]
    store = st.selectbox('Store', sorted(c.store_id.unique()))
    st.dataframe(c[c.store_id == store].sort_values('ts', ascending=False).head(500)[['order_id', 'ts', 'gmv', 'discount', 'delivery_fee', 'cm', 'on_time']], use_container_width=True)

st.caption('Margin = 22% of (GMV − discount) + delivery fee − rider − packaging − night store cost. Refunds are not deducted. Repeat % = customers with 2+ orders within the current filters. Store cost applies from 28 Sep.')
