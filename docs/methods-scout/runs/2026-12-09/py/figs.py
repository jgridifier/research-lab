import numpy as np, pandas as pd, json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import stats
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
TEAL='#0f766e'; AMBER='#d97706'; MUTED='#94a3b8'; INK='#1f2937'
rng=np.random.default_rng(7)
book='Corning_mock'
Y=pd.read_csv(f'out/{book}/Y.csv',index_col=0); T=pd.read_csv(f'out/{book}/traits.csv',index_col=0)
yrs=Y.index.values; P=Y.values/Y.values.sum(); pi=P.sum(1)
fcodes=pd.Categorical(T['function.'] if 'function.' in T else T['function']).codes; F=fcodes.max()+1
a2=pd.read_csv(f'out/{book}/a2_b_function.csv')
# F1: CWM of 40 random function-level traits (fresh draws, illustration) with OLS p
fig,ax=plt.subplots(figsize=(6.2,4.0))
nsig=0; N=40
for d in range(N):
    z=rng.standard_normal(F)[fcodes]; cwm=(P@z)/pi; cwm=(cwm-cwm.mean())/cwm.std()
    p=stats.linregress(yrs,cwm).pvalue; sig=p<=0.05; nsig+=sig
    ax.plot(yrs,cwm,color=AMBER if sig else MUTED,alpha=0.9 if sig else 0.5,lw=1.6 if sig else 1)
rate=(a2.p_cwm<=0.05).mean()
ax.set_title(f'Usual view: spend-weighted mean of a RANDOM boilerplate feature by year\n{nsig}/{N} lines "significant" trends (OLS p ≤ 0.05; 500-draw rate {rate:.0%})',fontsize=10,loc='left')
ax.set_xlabel('fiscal year'); ax.set_ylabel('standardised weighted mean')
ax.plot([],[],color=AMBER,label='p ≤ 0.05 (false alarm)'); ax.plot([],[],color=MUTED,label='p > 0.05'); ax.legend(frameon=False,fontsize=8,loc='upper left')
fig.tight_layout(); fig.savefig('fig/dcca_std_cwm.png',dpi=160); plt.close(fig)
# F2: dc-CA one-axis plot: site scores + top trait correlations
for book in ['Corning_mock','MorganStanley_mock']:
    cs=pd.read_csv(f'out/{book}/dcca_site_lc.csv',index_col=0); ct=pd.read_csv(f'out/{book}/dcca_trait_cor.csv',index_col=0)
    ct=ct.reindex(ct.dcCA1.abs().sort_values(ascending=False).index).head(12)[::-1]
    lab=[s.replace('function.','function: ').replace('stated_','').replace('segment','segment: ').replace('discretionarymandatory','discretionary: mandatory').replace('discretionarydiscretionary','discretionary: discretionary').replace('intentrun','intent: run').replace('intenttransform','intent: transform').replace('intentgrow','intent: grow').replace('cost_typecapex-like','cost type: capex-like').replace('cost_typepeople','cost type: people').replace('X1','text component X1').replace('X2','text component X2').replace('X4','text component X4') for s in ct.index]
    fig,(a1,a2_)=plt.subplots(1,2,figsize=(8.6,4.2),gridspec_kw={'width_ratios':[1,2.1]})
    a1.plot(cs.index,cs.dcCA1,'-o',color=TEAL); a1.axhline(0,color=MUTED,lw=.8)
    a1.set_title('Year scores on axis 1',fontsize=10,loc='left'); a1.set_xlabel('fiscal year'); a1.set_ylabel('dc-CA axis 1')
    a2_.barh(range(len(ct)),ct.dcCA1,color=[TEAL if v>0 else AMBER for v in ct.dcCA1])
    a2_.set_yticks(range(len(ct))); a2_.set_yticklabels(lab,fontsize=8); a2_.axvline(0,color=MUTED,lw=.8)
    a2_.set_title('Program features most correlated with axis 1\n(right = gaining spend share over the years)',fontsize=10,loc='left'); a2_.set_xlabel('inter-set correlation with axis 1')
    lv=open('out/levels_p.txt').read().splitlines(); line=[l for l in lv if l.startswith(book+' L ')][0]
    fig.suptitle(f'dc-CA on {book.replace("_"," ")} (SYNTHETIC): labels × year, axis 1', fontsize=10.5, x=0.01, ha='left')
    fig.tight_layout(); fig.savefig(f'fig/dcca_axis1_{book.split("_")[0].lower()}.png',dpi=160); plt.close(fig)
# F3: false alarm rates grouped bars both books
s=json.load(open('out/a2_summary_500.json'))
fig,ax=plt.subplots(figsize=(7.8,5.0))
tests=[('p_hc1','panel OLS, HC1 SEs'),('p_cl','panel OLS, program-clustered'),('p_cf','panel OLS, function-clustered'),('p_cwm','weighted-mean trend (CWM)'),('p_max_free','max test, free permutation'),('p_max','dc-CA max test (restricted)')]
yy=np.arange(len(tests)); h=0.2; k=0
for book in ['Corning_mock','MorganStanley_mock']:
    for kind,col in [('a_program',TEAL),('b_function',AMBER)]:
        vals=[s[book][kind].get(t, s[book][kind]['p_max'] if t=='p_max_free' else np.nan) for t,_ in tests]
        ax.barh(yy+(k-1.5)*h,np.nan_to_num(vals),height=h,color=col,alpha=1.0 if book.startswith('Corning') else 0.55,label=f'{book.split("_")[0]} · {"program-level" if kind=="a_program" else "function-level (boilerplate)"} random trait')
        k+=1
ax.axvline(0.05,color=INK,ls='--',lw=1); ax.text(0.055,len(tests)-0.4,'5% nominal',fontsize=8)
ax.set_yticks(yy); ax.set_yticklabels([l for _,l in tests],fontsize=9); ax.set_xlabel('share of 500 random traits called significant at 5%')
ax.legend(frameon=False,fontsize=7.5,loc='upper center',bbox_to_anchor=(0.4,-0.14),ncol=2); ax.set_title('False alarms, SYNTHETIC mocks: 500 random features vs the time shift in spend',fontsize=9.5,loc='left')
fig.tight_layout(); fig.savefig('fig/dcca_false_alarms.png',dpi=160); plt.close(fig)
print('ok')
