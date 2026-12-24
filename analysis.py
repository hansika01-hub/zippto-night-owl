import pandas as pd, numpy as np
o=pd.read_parquet('data/clean_orders.parquet'); e=pd.read_csv('data/experiment_assignment.csv')
u=e.merge(pd.read_csv('data/customers.csv'),on='customer_id').set_index('customer_id')
def add(name,s): u[name]=s.reindex(u.index).fillna(0)
pre,post=o[~o.post],o[o.post]; ng=post[post.night]
add('pre_orders',pre.groupby('customer_id').size()); add('pre_gmv',pre.groupby('customer_id').gmv.sum())
add('night_orders',ng.groupby('customer_id').size()); add('converted',(u.night_orders>0).astype(float))
add('night_cm',ng.groupby('customer_id').cm.sum()); add('day_orders',post[~post.night].groupby('customer_id').size())
add('total_cm',post.groupby('customer_id').cm.sum()); u['tenure']=(pd.Timestamp('2026-09-28')-pd.to_datetime(u.signup_date)).dt.days
def test(d,m):
    a,b=d[d.experiment_group=='free_delivery'][m],d[d.experiment_group=='control'][m]
    diff=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b))
    from math import erfc
    return dict(metric=m,free=a.mean(),control=b.mean(),diff=diff,lo=diff-1.96*se,hi=diff+1.96*se,p=erfc(abs(diff/se)/2**.5))
print('BALANCE\n',pd.DataFrame([test(u,m) for m in ['pre_orders','pre_gmv','tenure']]).to_string(index=False))
print(pd.crosstab(u.city,u.experiment_group), u.experiment_group.value_counts())
print('EFFECTS\n',pd.DataFrame([test(u,m) for m in ['converted','night_orders','day_orders','night_cm','total_cm']]).to_string(index=False))
# per-order metrics: user-level (ratio) view, among night converters
c=u[u.converted==1].copy(); add2=ng.groupby('customer_id')
c['freq']=c.night_orders; c['aov']=add2.gmv.mean(); c['cm_order']=add2.cm.mean()
print('CONVERTERS (post-treatment selection)\n',pd.DataFrame([test(c,m) for m in ['freq','aov','cm_order']]).to_string(index=False))
ng=ng.assign(week=(ng.ts-pd.Timestamp('2026-09-28')).dt.days//7+1); rows=[]
for w,g in ng.groupby('week'):
    u['w']=g.groupby('customer_id').size().reindex(u.index).fillna(0); r=test(u,'w')
    rows.append((w,100*r['diff']/r['control'],100*r['lo']/r['control'],100*r['hi']/r['control']))
print('NOVELTY week, lift%, lo, hi\n',pd.DataFrame(rows).to_string(index=False))
# BONUS 1: day behaviour of night users (difference-in-differences, correlational)
u['is_night']=np.where(u.converted==1,'night user','never night')
u['pre_day_wk']=u.pre_orders/8; u['post_day_wk']=u.day_orders/8
print('BONUS day orders/week\n',u.groupby('is_night')[['pre_day_wk','post_day_wk']].mean())
# BONUS 2: forecast = weekday average x linear trend, 14-day backtest
d=ng.groupby(ng.ts.dt.normalize()).size().asfreq('D',fill_value=0)
def fc(train,idx):
    x=np.arange(len(train)); b,a=np.polyfit(x[-28:],train.values[-28:],1)
    fit=a+b*x; f=(train/fit).groupby(train.index.dayofweek).mean()
    level=a+b*x[-1]
    return pd.Series(level*f.reindex(idx.dayofweek).values,index=idx)
print('backtest MAPE%',100*(abs(fc(d[:-14],d.index[-14:])-d[-14:])/d[-14:]).mean())
f=fc(d,pd.date_range(d.index[-1]+pd.Timedelta('1D'),periods=28)); f.round().to_csv('forecast.csv',header=['night_orders'])
print('actual weekly',d.resample('7D').sum().tolist(),'forecast weekly',f.resample('7D').sum().round().tolist())
