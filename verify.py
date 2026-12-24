import pandas as pd
o=pd.read_csv('data/orders.csv.gz');utc=o.created_at.str.endswith('Z')
o['t']=pd.to_datetime(o.created_at.str.replace('Z','').str.replace('T',' '))+pd.to_timedelta(utc*330,unit='m')
n0=len(o);print('Q11',utc.sum())
o=o.drop_duplicates(['order_id','status']);print('Q10',n0-len(o))
o=o[~o.is_test]
o['city']=o.store_id.str[1:4].map({'BEN':'Bengaluru','MUM':'Mumbai','GUR':'Gurugram','HYD':'Hyderabad'})
ref=o[o.status=='REFUNDED'];ref=(-ref.gmv).groupby(ref.order_id.str[:-2]).sum()
d=o[o.status=='DELIVERED'].copy();d['ref']=d.order_id.map(ref).fillna(0);print('Q1',len(d))
p=d[d.t>='2026-09-28'].copy();p['night']=p.t.dt.hour<4
print('Q2',(p.gmv-p.ref).groupby(p.city).sum().sort_values(ascending=False).round(2).to_dict())
print('Q3',100*p.night.mean())
p['ontime']=p.delivered_minutes<=p.promised_minutes
g=p.groupby('night');print('Q4',g.gmv.mean().to_dict(),'\nQ5',(100*g.ontime.mean()).to_dict(),'\nQ9',(100*g.ref.sum()/g.gmv.sum()).to_dict())
rider=pd.read_csv('data/cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
p['pre']=.22*(p.gmv-p.discount)+p.delivery_fee-p.t.dt.hour.map(rider)-7
s=pd.read_csv('data/stores.csv');s=s[s.night_enabled];days=(p.t.max().normalize()-pd.Timestamp('2026-09-28')).days+1
cost=2300*days*s.groupby('city').size()
night=p[p.night];print('stores',len(s),'days',days)
print('Q6 night',(night.pre.sum()-cost.sum())/len(night),'day',p[~p.night].pre.mean())
print('Q7',((night.groupby('city').pre.sum()-cost)/night.groupby('city').size()).to_dict())
c=night.customer_id.value_counts();print('Q8',100*(c>=2).mean())
e=pd.read_csv('data/experiment_assignment.csv');users=e.experiment_group.value_counts()
m=night.merge(e,on='customer_id').experiment_group.value_counts();r=m/users;print('Q12',r.to_dict(),100*(r.free_delivery/r.control-1))
# memo claims
share=2300/night.groupby(['store_id',night.t.dt.date]).order_id.transform('size')
x=night.assign(cm=night.pre-share).merge(e,on='customer_id')
print('pooled cm/order by group',x.groupby('experiment_group').cm.mean().to_dict())
print('variable cm',night.pre.mean(),'breakeven',2300/night.pre.mean(),'actual',len(night)/len(s)/days,'loss',night.pre.sum()-cost.sum())
