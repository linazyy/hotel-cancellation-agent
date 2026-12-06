import sys, pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
df=pd.read_csv(sys.argv[1])
df['PRT']=np.where(df.country=='PRT','PRT','nonPRT')
df['lead_bin']=pd.cut(df.lead_time,[-1,7,30,90,180,365,1000])
df['prev_canc']=(df.previous_cancellations>0).astype(int)
print(pd.crosstab(df.PRT,df.market_segment,df.is_canceled,aggfunc='mean').round(2))
print(pd.crosstab(df.PRT,df.market_segment))
print(pd.crosstab([df.hotel,df.PRT],df.market_segment,df.is_canceled,aggfunc='mean').round(2))
print(pd.crosstab(df.prev_canc,df.market_segment,df.is_canceled,aggfunc='mean').round(2))
print(pd.crosstab(df.prev_canc,df.market_segment))
print(pd.crosstab(df.prev_canc,df.PRT))
print(df.previous_cancellations.value_counts().sort_index())
print(df.groupby(df.previous_cancellations.clip(upper=3)).is_canceled.agg(['count','mean']).round(3))
# agents PRT share
a=df.groupby('agent').agg(n=('is_canceled','size'),canc=('is_canceled','mean'),prt=('PRT',lambda s:(s=='PRT').mean()),lead=('lead_time','median'),grp=('market_segment',lambda s:(s=='Groups').mean()))
print(a[a.n>=200].sort_values('canc',ascending=False).round(2))
# requests within online TA
ota=df[df.market_segment=='Online TA']
print(ota.groupby(ota.total_of_special_requests.clip(upper=2)).is_canceled.agg(['count','mean']).round(3))
print(ota.groupby(ota.booking_changes.clip(upper=1)).is_canceled.agg(['count','mean']).round(3))
print(ota.groupby('lead_bin',observed=True).is_canceled.agg(['count','mean']).round(3))
# groups detail
g=df[df.market_segment=='Groups']
print(g.groupby(['hotel','PRT']).is_canceled.agg(['count','mean']).round(3))
print(g.groupby('lead_bin',observed=True).is_canceled.agg(['count','mean']).round(3))
print(g.customer_type.value_counts())
# adr by month & cancel within City
print(df.groupby(['hotel','is_canceled']).adr.median())
# lost revenue share
df['nights']=df.stays_in_weekend_nights+df.stays_in_week_nights
df['rev']=df.adr*df.nights
seg=df.groupby('market_segment').apply(lambda x: pd.Series({'n':len(x),'canc_rate':x.is_canceled.mean(),'canc_rev':x.rev[x.is_canceled==1].sum()}))
seg['share_canc_rev']=seg.canc_rev/seg.canc_rev.sum()
print(seg.sort_values('canc_rev',ascending=False).round(3))
print('total canc rev',df.rev[df.is_canceled==1].sum(), 'kept',df.rev[df.is_canceled==0].sum())
# compound high-risk rule
hr=(df.lead_time>90)&(df.total_of_special_requests==0)&(df.market_segment.isin(['Groups','Online TA','Offline TA/TO']))
print('HR rule',hr.mean().round(3),df.is_canceled[hr].mean().round(3),df.is_canceled[~hr].mean().round(3), 'share of cancels', (df.is_canceled[hr].sum()/df.is_canceled.sum()).round(3))
low=(df.lead_time<=7)|(df.required_car_parking_spaces>0)|(df.is_repeated_guest==1)
print('low',low.mean().round(3),df.is_canceled[low].mean().round(3))
# logistic regression no leakage
try:
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.model_selection import cross_val_score
    from sklearn.inspection import permutation_importance
    from sklearn.model_selection import train_test_split
    X=pd.DataFrame({'lead_time':df.lead_time,'city':(df.hotel=='City Hotel').astype(int),'PRT':(df.PRT=='PRT').astype(int),
      'prev_canc':df.prev_canc,'prev_ok':(df.previous_bookings_not_canceled>0).astype(int),'repeat':df.is_repeated_guest,
      'requests':df.total_of_special_requests,'changes':df.booking_changes,'waitlist':(df.days_in_waiting_list>0).astype(int),
      'adr':df.adr,'nights':df.nights,'adults':df.adults,'kids':((df.children.fillna(0)+df.babies)>0).astype(int),
      'agent_missing':df.agent.isna().astype(int),'company':df.company.notna().astype(int)})
    X=X.join(pd.get_dummies(df.market_segment,prefix='seg',dtype=int).drop(columns='seg_Direct'))
    X=X.join(pd.get_dummies(df.customer_type,prefix='ct',dtype=int).drop(columns='ct_Transient'))
    y=df.is_canceled
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.3,random_state=0,stratify=y)
    gb=GradientBoostingClassifier(random_state=0).fit(Xtr,ytr)
    from sklearn.metrics import roc_auc_score
    print('GB AUC',roc_auc_score(yte,gb.predict_proba(Xte)[:,1]).round(3))
    pi=permutation_importance(gb,Xte,yte,scoring='roc_auc',n_repeats=5,random_state=0)
    print(pd.Series(pi.importances_mean,X.columns).sort_values(ascending=False).round(4).head(15))
    Xs=X.copy(); Xs['lead_time']=Xs.lead_time/100; Xs['adr']=Xs.adr/100
    lr=LogisticRegression(max_iter=2000).fit(Xs,y)
    print('odds ratios'); print(pd.Series(np.exp(lr.coef_[0]),X.columns).sort_values(ascending=False).round(2))
    p=gb.predict_proba(Xte)[:,1]; d=pd.DataFrame({'p':p,'y':yte.values}); d['dec']=pd.qcut(d.p,10,labels=False)
    print(d.groupby('dec').y.agg(['count','mean']).round(3))
except ImportError as e: print('no sklearn',e)
