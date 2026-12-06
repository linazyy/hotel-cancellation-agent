import pandas as pd, numpy as np, sys
pd.set_option('display.width',200); pd.set_option('display.max_columns',20)
df=pd.read_csv(sys.argv[1]).drop(columns=['guest_name','guest_email'])
nr=df.deposit_type=='Non Refund'
print('prev_cxl=1 that are NonRefund:', nr[df.previous_cancellations>0].mean())
print('PRT share of NonRefund vs overall', df[nr].country.eq('PRT').mean(), df.country.eq('PRT').mean())
print('NonRefund special requests mean', df[nr].total_of_special_requests.mean(), 'parking', df[nr].required_car_parking_spaces.mean(), 'agent top', df[nr].agent.value_counts().head(3).to_dict())
print('Groups share of cancellations from NonRefund:', nr[(df.market_segment=='Groups')&(df.is_canceled==1)].mean())
print('share of all cancellations that are NonRefund', nr[df.is_canceled==1].mean())
nd=df[~nr].copy()
print('\n--- No Deposit only, base', nd.is_canceled.mean())
nd['lead_bin']=pd.cut(nd.lead_time,[-1,7,30,90,180,365,1000])
for c in ['market_segment','hotel','lead_bin','customer_type']:
    print(nd.groupby(c,observed=True).is_canceled.agg(['mean','size']).round(3))
nd['prt']=nd.country.eq('PRT')
print(nd.groupby('prt').is_canceled.agg(['mean','size']).round(3))
nd['prev']=nd.previous_cancellations>0
print(nd.groupby('prev').is_canceled.agg(['mean','size']).round(3))
nd['req']=nd.total_of_special_requests.clip(upper=2)
print(pd.pivot_table(nd,'is_canceled','lead_bin','req',observed=True).round(2))
print(pd.pivot_table(nd[nd.market_segment=='Online TA'],'is_canceled','lead_bin','hotel',observed=True,aggfunc=['mean','size']).round(2))
# Multivariate: logistic regression on booking-time features only
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import cross_val_score
from sklearn.inspection import permutation_importance
X=df.copy()
X['total_nights']=X.stays_in_weekend_nights+X.stays_in_week_nights
X['prt']=X.country.eq('PRT').astype(int)
X['prev_cxl']=(X.previous_cancellations>0).astype(int)
X['has_agent']=X.agent.notna().astype(int)
X['log_lead']=np.log1p(X.lead_time)
X['kids']=((X.children.fillna(0)+X.babies)>0).astype(int)
num=['log_lead','total_nights','adults','kids','is_repeated_guest','prev_cxl','previous_bookings_not_canceled','total_of_special_requests','adr','prt','has_agent']
cat=['hotel','deposit_type','market_segment','customer_type','meal','arrival_date_month']
M=pd.get_dummies(X[num+cat],columns=cat,drop_first=True).astype(float)
y=X.is_canceled
gb=GradientBoostingClassifier(random_state=0)
print('GB AUC (booking-time feats)', cross_val_score(gb,M,y,cv=5,scoring='roc_auc').mean().round(3))
from sklearn.model_selection import train_test_split
Xtr,Xte,ytr,yte=train_test_split(M,y,test_size=.3,random_state=0,stratify=y)
gb.fit(Xtr,ytr)
pi=permutation_importance(gb,Xte,yte,scoring='roc_auc',n_repeats=5,random_state=0)
print(pd.Series(pi.importances_mean,index=M.columns).sort_values(ascending=False).head(12).round(3))
# standardized logit on no-deposit subset for direction
from sklearn.preprocessing import StandardScaler
sub=~nr.values
Ms=M[sub].drop(columns=[c for c in M.columns if c.startswith('deposit')])
Z=pd.DataFrame(StandardScaler().fit_transform(Ms),columns=Ms.columns)
lr=LogisticRegression(max_iter=2000,C=1.0).fit(Z,y[sub])
co=pd.Series(lr.coef_[0],index=Ms.columns)
print('\nLogit (No Deposit, std coefs) top +/-'); print(co.sort_values().round(2).iloc[list(range(8))+list(range(-10,0))])
# no-show subset
print(df.reservation_status.value_counts())
# Online TA: same-guest-like duplicates
print('dups ignoring PII', df.duplicated().sum(), 'among cancelled', df[df.is_canceled==1].duplicated().sum())
