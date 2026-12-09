import numpy as np, pandas as pd, json
from sklearn.metrics import roc_auc_score
BASE='/workspace/q2-mock-zbb/output'
res={}
for book,clus in [('Corning_mock','ai_datacenter_demand'),('MorganStanley_mock','wealth_fee_based_growth')]:
    Y=pd.read_csv(f'out/{book}/Y.csv',index_col=0); T=pd.read_csv(f'out/{book}/traits.csv',index_col=0)
    S=pd.read_csv(f'out/{book}/dcca_species_scores.csv',index_col=0).loc[Y.columns]
    pk=Y.sum(0).values; pk=pk/pk.sum()
    # weighted regression of snc1 on lc1
    X=np.c_[np.ones(len(S)),S.lc1.values]; W=np.sqrt(pk)[:,None]
    b=np.linalg.lstsq(X*W,S.snc1.values*W[:,0],rcond=None)[0]; S['res1']=S.snc1-X@b
    # OLS slope per program
    h=pd.read_csv(f'{BASE}/{book}/history.csv'); h=h[h.actual_usd>0]
    def slope(g):
        if len(g)<4: return np.nan
        return np.polyfit(g.fiscal_year,np.log(g.actual_usd),1)[0]
    sl=h.groupby('program_id').apply(slope).reindex(Y.columns)
    S['slope']=sl
    Td=pd.get_dummies(T.drop(columns=[c for c in T.columns if c.startswith('X')]),drop_first=True).astype(float)
    Xo=np.c_[np.ones(len(T)),Td.values,T[[f'X{j}' for j in range(1,11)]].values]
    ok=S.slope.notna().values
    bo=np.linalg.lstsq(Xo[ok],S.slope.values[ok],rcond=None)[0]
    S['slope_fit']=np.nan; S.loc[ok,'slope_fit']=Xo[ok]@bo; S['slope_res']=S.slope-S.slope_fit
    gt=json.load(open(f'{BASE}/{book}/ground_truth.json'))
    C=[c for c in gt['latent_clusters'] if c['cluster_id']==clus][0]
    mem={m['program_id']:m for m in C['members']}
    S['mem']=[pid in mem for pid in S.index]; S['mem_hidden']=[pid in mem and not mem[pid]['text_reveals_cluster'] for pid in S.index]
    dec={m['program_id'] for m in gt['mismatch_text_vs_numbers'] if m['mismatch_type']=='stated_growth_actually_declining'}
    S['dec']=[pid in dec for pid in S.index]
    Sc=S[ok].copy()
    out={'n_common':int(ok.sum()),'n_mem':int(Sc.mem.sum()),'n_hidden':int(Sc.mem_hidden.sum()),'n_dec':int(Sc.dec.sum())}
    def auc(y,s): return float(roc_auc_score(y,s))
    for nm,col,sign in [('dcca_observed_snc1','snc1',1),('dcca_fitted_lc1','lc1',1),('dcca_residual','res1',1),('ols_slope','slope',1),('ols_fitted','slope_fit',1),('ols_residual','slope_res',1)]:
        s=sign*Sc[col].values
        hid=Sc[(Sc.mem_hidden)|(~Sc.mem)]
        out[nm]={'auc_cluster':auc(Sc.mem,s),'auc_hidden_members_vs_nonmembers':auc(hid.mem_hidden,sign*hid[col]),'auc_growth_declining_neg':auc(Sc.dec,-s)}
    out['corr_snc1_slope']=float(np.corrcoef(Sc.snc1,Sc.slope)[0,1]); out['corr_res1_slope_res']=float(np.corrcoef(Sc.res1,Sc.slope_res)[0,1])
    res[book]=out; print(book,json.dumps(out,indent=1))
    S.to_csv(f'out/{book}/a3_scores.csv')
json.dump(res,open('out/a3_summary.json','w'),indent=1)
