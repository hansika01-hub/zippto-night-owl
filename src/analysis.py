import pandas as pd, numpy as np
o=pd.read_parquet('data/clean_orders.parquet'); e=pd.read_csv('data/experiment_assignment.csv')
u=e.merge(pd.read_csv('data/customers.csv'),on='customer_id').set_index('customer_id')
def add(name,s): u[name]=s.reindex(u.index).fillna(0)
pre,post=o[~o.post],o[o.post]; ng=post[post.night]
add('pre_orders',pre.groupby('customer_id').size()); add('pre_gmv',pre.groupby('customer_id').gmv.sum())
add('night_orders',ng.groupby('customer_id').size()); add('converted',(u.night_orders>0).astype(float))
add('night_cm',ng.groupby('customer_id').cm.sum()); add('day_orders',post[~post.night].groupby('customer_id').size()) 
add('post_gmv',post.groupby('customer_id').gmv.sum())
add('total_cm',post.groupby('customer_id').cm.sum()); u['tenure']=(pd.Timestamp('2026-09-28')-pd.to_datetime(u.signup_date)).dt.days
def test(d,m):
    a,b=d[d.experiment_group=='free_delivery'][m],d[d.experiment_group=='control'][m]
    diff=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b))
    from math import erfc
    return dict(metric=m,free=a.mean(),control=b.mean(),diff=diff,lo=diff-1.96*se,hi=diff+1.96*se,p=erfc(abs(diff/se)/2**.5))
print('BALANCE\n',pd.DataFrame([test(u,m) for m in ['pre_orders','pre_gmv','tenure']]).to_string(index=False))
print(pd.crosstab(u.city,u.experiment_group), u.experiment_group.value_counts())
from scipy.stats import chi2_contingency
city_table = pd.crosstab(u.city, u.experiment_group)
chi2, p, dof, expected = chi2_contingency(city_table)
print("\nCITY RANDOMISATION TEST")
print("Chi-square:", chi2)
print("Degrees of freedom:", dof)
print("P-value:", p)
print('EFFECTS\n',pd.DataFrame([test(u,m) for m in ['converted','night_orders','day_orders','post_gmv','night_cm','total_cm']]).to_string(index=False))
# per-order metrics: user-level (ratio) view, among night converters
c=u[u.converted==1].copy(); add2=ng.groupby('customer_id')
c['freq']=c.night_orders; c['aov']=add2.gmv.mean(); c['cm_order']=add2.cm.mean()
print('CONVERTERS (post-treatment selection)\n',pd.DataFrame([test(c,m) for m in ['freq','aov','cm_order']]).to_string(index=False))
# NOVELTY EFFECT: weekly lift with user-level bootstrap confidence intervals

ng=ng.assign(
    week=(ng.ts-pd.Timestamp('2026-09-28')).dt.days//7+1
)

rng=np.random.default_rng(42)
rows=[]

for w,g in ng.groupby('week'):

    # Count night orders for every assigned customer, including zero-order users
    counts=g.groupby('customer_id').size().reindex(u.index).fillna(0)

    free=counts[u.experiment_group=='free_delivery'].to_numpy()
    control=counts[u.experiment_group=='control'].to_numpy()

    # Actual observed weekly lift
    free_mean=free.mean()
    control_mean=control.mean()
    lift=(free_mean/control_mean-1)*100

    # Bootstrap: resample customers independently within each group
    boot_lifts=[]

    for i in range(1000):
        free_sample=rng.choice(free,size=len(free),replace=True)
        control_sample=rng.choice(control,size=len(control),replace=True)

        fm=free_sample.mean()
        cm=control_sample.mean()

        if cm>0:
            boot_lifts.append((fm/cm-1)*100)

    # 95% bootstrap confidence interval
    lo,hi=np.percentile(boot_lifts,[2.5,97.5])

    rows.append((w,lift,lo,hi))

print(
    'NOVELTY: weekly lift% and bootstrap 95% CI\n',
    pd.DataFrame(rows,columns=['week','lift_pct','ci_lower','ci_upper']).to_string(index=False)
)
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
