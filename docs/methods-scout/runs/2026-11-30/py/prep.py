import pandas as pd, numpy as np
def load():
    d=pd.read_csv('q3_pim_panel.csv'); d=d[d.payout_rwa.notna()].copy()
    d['D']=d['div']; d['B']=d['gross_bb']; d['NI']=d['BHCK4340']; d['R']=d.NI-d.D-d.B; d['P']=d.D+d.B
    for c,n in [('drawdown','dd'),('income_pretax_net_rate','pt'),('loss_total_loan_rate','ll')]:
        d[n+'_z']=d.groupby('year')[c].transform(lambda s:(s-s.mean())/s.std(ddof=0))
    d['scb_z']=d.groupby('year')['scb'].transform(lambda s:(s-s.mean())/(s.std(ddof=0) if s.std(ddof=0)>0 else 1))
    d['b1']=np.where((d.NI>0)&(d.R>0)&(d.P>0),np.log(d.P.clip(lower=1e-9)/d.R.clip(lower=1e-9)),np.nan)
    d['b2']=np.where((d.D>0)&(d.B>0)&(d.NI>0),np.log(d.D.clip(lower=1e-9)/d.B.clip(lower=1e-9)),np.nan)
    d['pr']=np.where(d.NI>0,d.P/d.NI.where(d.NI>0),np.nan)   # gross payout / NI
    d['dsh']=np.where(d.P>0,d.D/d.P.where(d.P>0),np.nan)     # dividend share of gross payout
    return d
