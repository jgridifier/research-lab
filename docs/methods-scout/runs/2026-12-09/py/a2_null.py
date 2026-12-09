import numpy as np, pandas as pd, json, itertools, sys, time
from scipy import stats
rng=np.random.default_rng(20261209)
BASE='/workspace/q2-mock-zbb/output'
NDRAW=int(sys.argv[1]) if len(sys.argv)>1 else 500
res={}
for book,clus in [('Corning_mock','ai_datacenter_demand'),('MorganStanley_mock','wealth_fee_based_growth')]:
    t0=time.time()
    Y=pd.read_csv(f'out/{book}/Y.csv',index_col=0); T=pd.read_csv(f'out/{book}/traits.csv',index_col=0)
    years=Y.index.values.astype(float); n,K=Y.shape
    P=Y.values/Y.values.sum(); pi=P.sum(1); pk=P.sum(0)
    tc=years-years.mean()
    def wstd(v,w): m=(w*v).sum(); s=np.sqrt((w*(v-m)**2).sum()); return (v-m)/s
    tt=wstd(years,pi)
    # site perms (all)
    perms=np.array(list(itertools.permutations(range(n))))
    TT=np.array([wstd(years[p],pi) for p in perms])   # n_perm x n  (t permuted across sites)
    Wsite=TT@P            # n_perm x K : w_k under site perm
    w0=tt@P
    def fc(z):  # fourth-corner correlation, z length K
        return wstd(z,pk)@w0
    def fc_rows(Z): # rows of Z
        m=(Z*pk).sum(1,keepdims=True); s=np.sqrt(((Z-m)**2*pk).sum(1,keepdims=True)); return ((Z-m)/s)@w0
    # panel pieces
    h=pd.read_csv(f'{BASE}/{book}/history.csv'); h=h[h.actual_usd>0]
    prog=pd.Categorical(h.program_id,categories=Y.columns); ki=prog.codes; yi=pd.Categorical(h.fiscal_year,categories=Y.index.values).codes
    ly=np.log(h.actual_usd.values); N=len(ly)
    # two-way FE annihilator via alternating projections (demeaning) on columns
    def twfe_resid(V,iters=200):
        V=V.copy().astype(float)
        if V.ndim==1: V=V[:,None]
        for _ in range(iters):
            old=V.copy()
            for g,G in ((ki,K),(yi,n)):
                cnt=np.bincount(g,minlength=G).astype(float); cnt[cnt==0]=1
                for j in range(V.shape[1]):
                    V[:,j]-=(np.bincount(g,weights=V[:,j],minlength=G)/cnt)[g]
            if np.abs(V-old).max()<1e-12: break
        return V
    e=twfe_resid(ly)[:,0]
    # R = M D, D[(i,k),k]=t_i  -> compute residualized regressor for a given z directly: x = M (z_k t_i)
    func=T['function.'] if 'function.' in T else T['function']
    fcodes=pd.Categorical(func).codes; F=fcodes.max()+1
    def tests(z, restrict=None):
        x=twfe_resid(z[ki]*tc[yi])[:,0]
        b=(x@e)/(x@x); u=e-b*x
        dof=N-K-n-1
        se_hc1=np.sqrt((x**2*u**2).sum()*N/dof)/(x@x)
        sc=np.bincount(ki,weights=x*u,minlength=K); se_cl=np.sqrt((sc**2).sum()*K/(K-1))/(x@x)
        fk=fcodes[ki]; sf=np.bincount(fk,weights=x*u,minlength=F); se_cf=np.sqrt((sf**2).sum()*F/(F-1))/(x@x)
        p_hc1=2*stats.norm.sf(abs(b/se_hc1)); p_cl=2*stats.norm.sf(abs(b/se_cl)); p_cf=2*stats.t.sf(abs(b/se_cf),F-1)
        cwm=(P@z)/pi; sl=stats.linregress(years,cwm); p_cwm=sl.pvalue
        r0=fc(z)
        # species-level perms
        if restrict is None:
            Zp=np.array([rng.permutation(z) for _ in range(999)])
        else:
            fv=restrict  # function-level values (length F)
            Zp=np.array([rng.permutation(fv)[fcodes] for _ in range(999)])
        rs=fc_rows(Zp); p_sp=(1+(np.abs(rs)>=abs(r0)-1e-12).sum())/1000
        zs=wstd(z,pk); rsite=Wsite@zs; p_site=(np.abs(rsite)>=abs(r0)-1e-12).mean()
        return dict(p_hc1=p_hc1,p_cl=p_cl,p_cf=p_cf,p_cwm=p_cwm,p_sp=p_sp,p_site=p_site,p_max=max(p_sp,p_site),r=r0)
    out={}
    for kind in ['a_program','b_function']:
        rows=[]
        for d in range(NDRAW):
            if kind=='a_program':
                z=rng.standard_normal(K); rows.append(tests(z))
            else:
                fv=rng.standard_normal(F); z=fv[fcodes]
                r1=tests(z,restrict=fv); r2=tests(z)  # restricted and free species perms
                r1['p_max_free']=r2['p_max']; r1['p_sp_free']=r2['p_sp']; rows.append(r1)
        df=pd.DataFrame(rows); df.to_csv(f'out/{book}/a2_{kind}.csv',index=False)
        out[kind]={c:float((df[c]<=0.05).mean()) for c in df.columns if c.startswith('p_')}
        print(book,kind,{k:round(v,3) for k,v in out[kind].items()},flush=True)
    gt=json.load(open(f'{BASE}/{book}/ground_truth.json'))
    mem={m['program_id'] for c in gt['latent_clusters'] if c['cluster_id']==clus for m in c['members']}
    z=np.array([1.0 if pid in mem else 0.0 for pid in Y.columns])
    out['power_planted_cluster']={**{k:float(v) for k,v in tests(z).items()},'cluster':clus,'n_members':int(z.sum())}
    print(book,'planted',out['power_planted_cluster'])
    out['n_site_perms']=len(perms); out['min_site_p']=float(2/len(perms))
    # parity export: 3 draws of z for douconca
    zz=rng.standard_normal((K,3)); pd.DataFrame(zz,index=Y.columns,columns=['z1','z2','z3']).to_csv(f'out/{book}/parity_z.csv')
    out['parity_r_python']=[float(fc(zz[:,j])) for j in range(3)]
    res[book]=out; print(book,'secs',round(time.time()-t0,1))
json.dump(res,open(f'out/a2_summary_{NDRAW}.json','w'),indent=1)
