"""Build weekly and monthly public-aggregate panels for the wsyn Q1 run (2026-12-01)."""
import json, numpy as np, pandas as pd
D = '/workspace/methods-scout/2026-12-01/data/'
CL = ['USTET', 'UST', 'FGEM', 'FGM', 'OM', 'CS']
f = {}
for side in ['FTD', 'FTR']:
    for c in CL:
        k = f'PD{side}-{c}'
        ts = json.load(open(D + f'fails_{k}.json'))['pd']['timeseries']
        s = pd.Series({pd.Timestamp(r['asofdate']): float(r['value']) for r in ts if r['value'] not in ('', '*', None)})
        f[f'{side}_{c}'] = s.sort_index()
F = pd.DataFrame(f)
o = {}
for m in ['TRIV1_TV_T', 'TRIV1_TV_AG', 'TRIV1_TV_CORD', 'TRIV1_TV_O', 'TRIV1_TV_TOT']:
    d = json.load(open(D + f'ofr_REPO-{m}-F.json'))
    o[m] = pd.Series({pd.Timestamp(a): b for a, b in d if b is not None}).sort_index()
O = pd.DataFrame(o)
# week = Thu..Wed ending on fails as-of Wednesday
Ow = O.resample('W-WED').mean()
W = F.join(Ow, how='inner')
W = W.loc['2014-08-27':'2026-06-24']
print('weekly', W.shape, W.index[0].date(), W.index[-1].date(), 'NA', int(W.isna().sum().sum()))
print('missing weeks', len(pd.date_range(W.index[0], W.index[-1], freq='W-WED')) - len(W))
print('zeros per col', (W[[c for c in W if c.startswith('FT')]] <= 0).sum().to_dict())
W.to_csv('out/weekly_panel.csv')
M = pd.read_csv('/workspace/ms-1114/q1/monthly.csv'); M.index = pd.PeriodIndex(M.period, freq='M')
Fm = F.resample('ME').mean(); Fm.index = Fm.index.to_period('M')
Om = O.resample('ME').mean(); Om.index = Om.index.to_period('M')
MM = Fm.join(Om, how='inner').join(M[['Secured_Prime Broker', 'Secured_Reverse Repo']], how='inner')
MM = MM.loc['2014-09':'2025-12']
print('monthly', MM.shape, MM.index[0], MM.index[-1], 'NA', int(MM.isna().sum().sum()))
MM.to_csv('out/monthly_panel.csv')
