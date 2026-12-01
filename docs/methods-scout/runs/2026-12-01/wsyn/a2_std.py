"""A2 standard: pooled OLS of dlog fails on dlog tri-party (matched classes), class FE; class-clustered and HAC SEs; weekly and 4-week changes."""
import json, numpy as np, pandas as pd, statsmodels.formula.api as smf
W = pd.read_csv('out/weekly_panel.csv', index_col=0, parse_dates=True)
F = pd.DataFrame({'Treasury': W.FTD_USTET + W.FTD_UST, 'Agency': W.FTD_FGEM + W.FTD_FGM, 'Corporate': W.FTD_CS, 'OtherMBS': W.FTD_OM})
T = pd.DataFrame({'Treasury': W.TRIV1_TV_T, 'Agency': W.TRIV1_TV_AG, 'Corporate': W.TRIV1_TV_CORD, 'OtherMBS': W.TRIV1_TV_O})
out = {}
for seg, sl in {'full': slice(None), 'pre2020': slice(None, '2019-12-31'), 'post2020': slice('2020-01-01', None)}.items():
    for h in (1, 4):
        lf = np.log(F.loc[sl] + 1).diff(h); lt = np.log(T.loc[sl] + 1).diff(h)
        if h > 1: lf, lt = lf.iloc[::h], lt.iloc[::h]
        d = pd.DataFrame({'y': lf.stack(), 'x': lt.stack()}).dropna().reset_index(); d.columns = ['date', 'cls', 'y', 'x']
        m1 = smf.ols('y ~ x + C(cls)', d).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(d.cls)[0]})
        m2 = smf.ols('y ~ x + C(cls)', d.sort_values('date')).fit(cov_type='HAC', cov_kwds={'maxlags': 4})
        m3 = smf.ols('y ~ x + C(cls) + C(date)', d).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(d.cls)[0]})
        out[f'{seg}_h{h}'] = dict(n=int(len(d)), slope=float(m1.params['x']), t_cluster=float(m1.tvalues['x']), t_hac=float(m2.tvalues['x']),
                                 r2=float(m1.rsquared), slope_weekFE=float(m3.params['x']), t_weekFE_cluster=float(m3.tvalues['x']))
json.dump(out, open('out/a2_std.json', 'w'), indent=1); print(json.dumps(out, indent=1))
