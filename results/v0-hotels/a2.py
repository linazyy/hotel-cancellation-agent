import sys, pandas as pd, numpy as np
pd.set_option('display.width',220); pd.set_option('display.max_rows',200); pd.set_option('display.max_columns',30)
df=pd.read_csv(sys.argv[1])
df['nights']=df.stays_in_weekend_nights+df.stays_in_week_nights
df['lead_bin']=pd.cut(df.lead_time,[-1,7,30,90,180,365,1000],labels=['0-7','8-30','31-90','91-180','181-365','365+'])
def r(g): return g.is_canceled.agg(rate='mean',n='size').round(3)

print('### Non Refund profile vs No Deposit')
for c in ['hotel','market_segment','customer_type','country']:
    x=pd.crosstab(df[c],df.deposit_type,normalize='columns').round(3)
    print(x.loc[x['Non Refund'].sort_values(ascending=False).index[:6]])
nr=df[df.deposit_type=='Non Refund']
print('NR median lead',nr.lead_time.median(),'vs ND',df[df.deposit_type=='No Deposit'].lead_time.median())
print('NR share of rows that are exact duplicates:',nr.duplicated(keep=False).mean().round(3),'| overall',df.duplicated(keep=False).mean().round(3))
print('NR special requests mean',nr.total_of_special_requests.mean().round(3),'NR repeat',nr.is_repeated_guest.mean().round(3))
print('NR top agents'); print(nr.agent.value_counts().head(8))
print('NR reservation_status', nr.reservation_status.value_counts())

nd=df[df.deposit_type=='No Deposit']
print('\n### Within No Deposit bookings')
print(r(nd.groupby('lead_bin',observed=True)))
print(r(nd.groupby('market_segment')).sort_values('rate',ascending=False))
print(r(nd.groupby(['hotel','market_segment'])).query('n>500').sort_values('rate',ascending=False))
print(r(nd.groupby(nd.previous_cancellations.clip(upper=2))))
print(r(nd.groupby(nd.total_of_special_requests.clip(upper=3))))
print(r(nd.groupby(['customer_type'])))

print('\n### Lead time x segment (no deposit), rate')
print(nd.pivot_table(index='market_segment',columns='lead_bin',values='is_canceled',aggfunc='mean',observed=True).round(2))

print('\n### ADR quartile (adr>0)')
p=nd[nd.adr>0].copy(); p['adr_q']=pd.qcut(p.adr,4)
print(r(p.groupby('adr_q',observed=True)))
print('\n### Stay length')
print(r(df.groupby(pd.cut(df.nights,[-1,0,2,4,7,14,100]),observed=True)))

print('\n### Dedup sensitivity')
dd=df.drop_duplicates()
print('dedup base',dd.is_canceled.mean().round(3))
for c in ['deposit_type','market_segment','lead_bin','hotel']:
    print(pd.concat([r(df.groupby(c,observed=True))['rate'].rename('all'),r(dd.groupby(c,observed=True))['rate'].rename('dedup')],axis=1))

print('\n### Agents: top by cancel volume (n>=1000)')
a=df.groupby('agent').agg(rate=('is_canceled','mean'),n=('is_canceled','size'),canc=('is_canceled','sum'))
a=a[a.n>=1000].sort_values('canc',ascending=False); a['share']=(a.canc/df.is_canceled.sum()).round(3); print(a.round(3).head(10))

print('\n### Lost revenue proxy (cancelled room-nights x ADR)')
df['rev']=df.adr*df.nights
lost=df[df.is_canceled==1].groupby(['hotel','market_segment']).rev.sum().sort_values(ascending=False)
print((lost/1e6).round(2).head(8)); print('total lost M',round(df[df.is_canceled==1].rev.sum()/1e6,2),'realized M',round(df[df.is_canceled==0].rev.sum()/1e6,2))

print('\n### Year trend'); print(r(df.groupby(['hotel','arrival_date_year'])))
print('\n### Cancellation timing: days before arrival')
c=df[df.reservation_status=='Canceled'].copy()
arr=pd.to_datetime(c.arrival_date_year.astype(str)+'-'+c.arrival_date_month+'-'+c.arrival_date_day_of_month.astype(str),format='%Y-%B-%d')
c['days_before']=(arr-pd.to_datetime(c.reservation_status_date)).dt.days
print(pd.cut(c.days_before,[-10,0,7,30,90,180,1000]).value_counts(normalize=True).sort_index().round(3))
print(c.groupby('deposit_type').days_before.median())
