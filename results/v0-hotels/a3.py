import sys, pandas as pd, numpy as np
df=pd.read_csv(sys.argv[1])
nd=df[df.deposit_type=='No Deposit'].copy()
nd=nd[nd.market_segment!='Undefined']
X=pd.DataFrame({
 'lead_100d':nd.lead_time/100,
 'prior_cancel':(nd.previous_cancellations>0).astype(int),
 'repeat_guest':nd.is_repeated_guest,
 'special_req_any':(nd.total_of_special_requests>0).astype(int),
 'adr_50':nd.adr.clip(0,500)/50,
 'nights':(nd.stays_in_weekend_nights+nd.stays_in_week_nights).clip(upper=14),
 'children':((nd.children.fillna(0)+nd.babies)>0).astype(int),
 'city_hotel':(nd.hotel=='City Hotel').astype(int),
})
for c,ref in [('market_segment','Direct'),('customer_type','Transient')]:
    d=pd.get_dummies(nd[c],prefix=c,dtype=int).drop(columns=f'{c}_{ref}'); X=pd.concat([X,d],axis=1)
y=nd.is_canceled.values
try:
    import statsmodels.api as sm
    m=sm.Logit(y,sm.add_constant(X.astype(float))).fit(disp=0)
    out=pd.DataFrame({'odds_ratio':np.exp(m.params),'p':m.pvalues}).round(3); print(out.sort_values('odds_ratio'))
except ImportError:
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    m=LogisticRegression(max_iter=2000).fit(X,y)
    print(pd.Series(np.exp(m.coef_[0]),index=X.columns).round(3).sort_values())
    print('AUC',roc_auc_score(y,m.predict_proba(X)[:,1]).round(3))
# dedup check
dd=nd.drop_duplicates()
print('\nOnline TA lead-time curve, deduped no-deposit:')
o=dd[dd.market_segment=='Online TA']
print(o.groupby(pd.cut(o.lead_time,[-1,7,30,90,180,365,1000]),observed=True).is_canceled.agg(['mean','size']).round(3))
print('\nprior cancel, deduped no-deposit:'); print(dd.groupby(dd.previous_cancellations>0).is_canceled.agg(['mean','size']).round(3))
