import numpy as np, pandas as pd, json
from scipy import stats
BASE='/workspace/q2-mock-zbb/output'; res={}
for book in ['Corning_mock','MorganStanley_mock']:
    T=pd.read_csv(f'out/{book}/traits.csv',index_col=0)
    S=pd.read_csv(f'out/{book}/a3_scores.csv',index_col=0); ok=S.slope.notna()
    y=S.slope[ok].values
    Td=pd.get_dummies(T.drop(columns=[c for c in T.columns if c.startswith('X')]),drop_first=True).astype(float).loc[ok.index[ok]]
    XL=np.c_[np.ones(ok.sum()),Td.values]; XLX=np.c_[XL,T.loc[ok.index[ok],[f'X{j}' for j in range(1,11)]].values]
    XX=np.c_[np.ones(ok.sum()),T.loc[ok.index[ok],[f'X{j}' for j in range(1,11)]].values]
    def fit(X):
        b,_,rk,_=np.linalg.lstsq(X,y,rcond=None); r=y-X@b; return (r@r), rk
    tss=((y-y.mean())**2).sum(); rssL,kL=fit(XL); rssLX,kLX=fit(XLX); rssX,kX=fit(XX)
    n=len(y); F=((rssL-rssLX)/(kLX-kL))/(rssLX/(n-kLX)); p=stats.f.sf(F,kLX-kL,n-kLX)
    res[book]={'n':n,'R2_L':1-rssL/tss,'R2_LX':1-rssLX/tss,'R2_X':1-rssX/tss,'F_add_X':F,'p_add_X':p,'df':[int(kLX-kL),int(n-kLX)]}
    print(book,{k:(round(v,4) if isinstance(v,float) else v) for k,v in res[book].items()})
json.dump(res,open('out/a1_ols_summary.json','w'),indent=1)
