import pandas as pd, numpy as np
mix=pd.read_csv('rl/docs/methods-scout/runs/2026-11-15/kairos/mix_monthly.csv').set_index('date')
m=pd.read_csv('/workspace/ms-1114/q1/monthly.csv').set_index('period')
X=pd.DataFrame({'pb':np.log(m['Secured_Prime Broker']),'rr':np.log(m['Secured_Reverse Repo']),
                'fails':np.log(m['fails_fin_ust']),'rate':m['dvp_on']})
d=mix.join(X,how='inner').loc['2018-05':'2025-12']
print(d.shape, d.index[0], d.index[-1], 'NA', int(d.isna().sum().sum()))
S=d[mix.columns].div(d[mix.columns].sum(1),axis=0)
out=S.copy(); out.columns=['s_'+c for c in S.columns]
out=out.join(d[['pb','rr','fails','rate']]); out['t']=np.arange(len(out))
out.index.name='month'; out.to_csv('out/panel.csv')
print(out[['pb','rr','fails','rate']].describe().round(3).to_string())
print('pb monthly change sd', round(float(out.pb.diff().sd() if hasattr(out.pb.diff(),'sd') else out.pb.diff().std()),5))
