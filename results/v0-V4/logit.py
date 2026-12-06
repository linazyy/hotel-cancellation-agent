import pandas as pd, numpy as np, sys
import statsmodels.formula.api as smf
df=pd.read_csv(sys.argv[1]).drop(columns=['guest_name','guest_email'])
df['prt']=df.country.eq('PRT').astype(int)
df['prev_cxl']=(df.previous_cancellations>0).astype(int)
df['lead100']=df.lead_time/100
df['nights']=(df.stays_in_weekend_nights+df.stays_in_week_nights).clip(upper=14)
df['req']=df.total_of_special_requests.clip(upper=3)
df['adr50']=df.adr/50
df['seg']=df.market_segment.replace({'Aviation':'Corporate','Complementary':'Direct','Undefined':'Direct'})
df['ctype']=df.customer_type
nd=df[df.deposit_type=='No Deposit']
f='is_canceled ~ lead100 + nights + req + adr50 + prt + prev_cxl + is_repeated_guest + C(hotel) + C(seg, Treatment("Direct")) + C(ctype, Treatment("Transient"))'
m=smf.logit(f,data=nd).fit(disp=0)
out=pd.DataFrame({'OR':np.exp(m.params),'lo':np.exp(m.conf_int()[0]),'hi':np.exp(m.conf_int()[1]),'p':m.pvalues}).round(3)
print(out.to_string()); print('pseudo R2',round(m.prsquared,3),'n',int(m.nobs))
# simple holdout AUC
from scipy.stats import mannwhitneyu
rng=np.random.default_rng(0); idx=rng.random(len(nd))<.7
m2=smf.logit(f,data=nd[idx]).fit(disp=0); p=m2.predict(nd[~idx]); yt=nd[~idx].is_canceled
u=mannwhitneyu(p[yt==1],p[yt==0]).statistic; print('holdout AUC',round(u/((yt==1).sum()*(yt==0).sum()),3))
# risk deciles
nd=nd.assign(p=m.predict(nd)); nd['dec']=pd.qcut(nd.p,10,labels=False)+1
print(nd.groupby('dec').is_canceled.agg(['mean','size']).round(3))
# top 20% capture
top=nd.dec>=9; print('top20% share of no-deposit cancellations', round(nd[top].is_canceled.sum()/nd.is_canceled.sum(),3))
# Online TA lead>90 zero requests
s=nd[(nd.seg=='Online TA')&(nd.lead_time>90)&(nd.req==0)]; print('OTA lead>90 req0', round(s.is_canceled.mean(),3), len(s))
s=nd[(nd.prt==1)&(nd.seg=='Online TA')]; print('PRT OTA', round(s.is_canceled.mean(),3), len(s))
print(df[df.is_canceled==1].reservation_status.value_counts(normalize=True).round(3))
