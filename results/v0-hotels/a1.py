import sys, pandas as pd, numpy as np
pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
df=pd.read_csv(sys.argv[1])
df['nights']=df.stays_in_weekend_nights+df.stays_in_week_nights
df['lead_bin']=pd.cut(df.lead_time,[-1,7,30,90,180,365,1000],labels=['0-7','8-30','31-90','91-180','181-365','365+'])
df['prev_canc']=np.where(df.previous_cancellations>0,'has prior cancel','none')
df['special_req']=df.total_of_special_requests.clip(upper=3)
df['parking']=(df.required_car_parking_spaces>0).map({True:'parking',False:'no parking'})
df['changes']=df.booking_changes.clip(upper=3)
df['has_agent']=df.agent.notna(); df['has_company']=df.company.notna()
df['party']=np.where((df.children.fillna(0)+df.babies)>0,'family',np.where(df.adults==1,'solo',np.where(df.adults==2,'couple','3+ adults')))
df['room_mismatch']=df.reserved_room_type!=df.assigned_room_type
def t(col,data=df,minn=200):
    g=data.groupby(col,observed=True).is_canceled.agg(rate='mean',n='size',cancels='sum')
    g['share_of_cancels']=g.cancels/data.is_canceled.sum()
    g=g[g.n>=minn].sort_values('rate',ascending=False)
    print(f'\n== {col} (base {data.is_canceled.mean():.1%})'); print(g.round(3))
for c in ['hotel','deposit_type','lead_bin','market_segment','distribution_channel','customer_type','prev_canc','is_repeated_guest','special_req','parking','changes','meal','party','arrival_date_month','has_agent','room_mismatch']:
    t(c)
top=df.country.value_counts().head(12).index
t('country',df[df.country.isin(top)])
