import sys, pandas as pd, numpy as np
pd.set_option('display.width',250)
df=pd.read_csv(sys.argv[1])
mi={m:i for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'],1)}
df['arr']=pd.to_datetime(dict(year=df.arrival_date_year,month=df.arrival_date_month.map(mi),day=df.arrival_date_day_of_month))
df['sd']=pd.to_datetime(df.reservation_status_date)
c=df[df.reservation_status=='Canceled'].copy()
c['days_before']=(c.arr-c.sd).dt.days
c['notice']=pd.cut(c.days_before,[-1000,-1,0,7,30,90,1000])
c['PRTgrp']=np.where((c.country=='PRT')&c.market_segment.isin(['Groups','Offline TA/TO']),'PRT Grp/Offline','Other')
print(pd.crosstab(c.notice,c.PRTgrp,normalize='columns').round(3))
print(c.groupby('PRTgrp').days_before.median())
print(c.groupby('market_segment').days_before.median())
# clustering: share of cancellations that share (status_date, arrival date, agent) with >=5 others
k=c.groupby(['sd','arr','agent'],dropna=False).size().rename('blk')
c=c.join(k,on=['sd','arr','agent'])
c['bulk']=c.blk>=5
print(c.groupby('PRTgrp').bulk.mean().round(3))
print('bulk share overall',c.bulk.mean().round(3))
# prev cancellations among the bulk group?
pc=df[df.previous_cancellations>0]
print(pc.market_segment.value_counts().head(), pc.hotel.value_counts(), pc.arrival_date_year.value_counts())
# within-strata lead effect excl PRT Grp/Offline & prev canc
m=~((df.country=='PRT')&df.market_segment.isin(['Groups','Offline TA/TO']))&(df.previous_cancellations==0)
r=df[m]; print('residual n',len(r),'rate',r.is_canceled.mean().round(3))
r=r.assign(lead_bin=pd.cut(r.lead_time,[-1,7,30,90,180,365,1000]))
print(pd.crosstab(r.lead_bin,r.hotel,r.is_canceled,aggfunc='mean').round(3))
print(r.groupby(r.total_of_special_requests.clip(upper=2)).is_canceled.agg(['count','mean']).round(3))
print(r.groupby('customer_type').is_canceled.agg(['count','mean']).round(3))
print(r.groupby('market_segment').is_canceled.agg(['count','mean']).round(3))
print(r.groupby(r.country.where(r.country.isin(r.country.value_counts().index[:6]),'Other')).is_canceled.agg(['count','mean']).round(3))
# numpy logistic regression on full data
X=pd.DataFrame({'lead_per100d':df.lead_time/100,'city':(df.hotel=='City Hotel').astype(int),'PRT':(df.country=='PRT').astype(int),
 'prev_canc':(df.previous_cancellations>0).astype(int),'prev_ok':(df.previous_bookings_not_canceled>0).astype(int),
 'any_request':(df.total_of_special_requests>0).astype(int),'any_change':(df.booking_changes>0).astype(int),
 'waitlist':(df.days_in_waiting_list>0).astype(int),'adr_per100':df.adr/100,'nights':df.stays_in_weekend_nights+df.stays_in_week_nights})
X=X.join(pd.get_dummies(df.market_segment,prefix='seg',dtype=int).drop(columns=['seg_Direct']))
X=X.join(pd.get_dummies(df.customer_type,prefix='ct',dtype=int).drop(columns='ct_Transient'))
cols=X.columns; A=np.c_[np.ones(len(X)),X.values.astype(float)]; y=df.is_canceled.values.astype(float)
b=np.zeros(A.shape[1])
for _ in range(50):
    p=1/(1+np.exp(-A@b)); W=p*(1-p); H=A.T@(A*W[:,None])+1e-6*np.eye(len(b)); b+=np.linalg.solve(H,A.T@(y-p))
se=np.sqrt(np.diag(np.linalg.inv(H)))
out=pd.DataFrame({'OR':np.exp(b[1:]),'lo':np.exp(b[1:]-1.96*se[1:]),'hi':np.exp(b[1:]+1.96*se[1:])},index=cols).round(2)
print(out.sort_values('OR',ascending=False))
p=1/(1+np.exp(-A@b))
from itertools import combinations
# AUC
o=np.argsort(p); ranks=np.empty(len(p)); ranks[o]=np.arange(1,len(p)+1)
n1=y.sum(); n0=len(y)-n1; print('AUC',round((ranks[y==1].sum()-n1*(n1+1)/2)/(n1*n0),3))
d=pd.DataFrame({'p':p,'y':y}); d['dec']=pd.qcut(d.p,10,labels=False)
print(d.groupby('dec').agg(n=('y','size'),pred=('p','mean'),act=('y','mean')).round(3))
