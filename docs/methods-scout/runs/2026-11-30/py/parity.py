import sys; sys.path.insert(0,'py'); import numpy as np, pandas as pd, json
from prep import load
def helmert(D):
    V=np.zeros((D-1,D))
    for i in range(1,D):
        V[i-1,:i]=1/i; V[i-1,i]=-1; V[i-1]*=np.sqrt(i/(i+1))
    return V
def ilr(X):
    L=np.log(X/ X.sum(1,keepdims=True)); L=L-L.mean(1,keepdims=True); return L@helmert(X.shape[1]).T
A=pd.read_csv('r/arctic_ilr.csv'); Y=ilr(A[['sand','silt','clay']].values)
# compositions ilr uses its own basis (ilrBase); compare via invariants: Aitchison distances and column-space (up to orthogonal rotation)
R=A[['ilr1','ilr2']].values
dpy=((Y[:,None]-Y[None])**2).sum(-1); dr=((R[:,None]-R[None])**2).sum(-1)
# rotation Procrustes
U,S,Vt=np.linalg.svd(Y.T@R); Q=U@Vt
out=dict(arctic_dist_maxabs=float(np.abs(dpy-dr).max()),arctic_coord_maxabs_after_rotation=float(np.abs(Y@Q-R).max()))
# regression: manova-equivalent; Pillai via numpy
import statsmodels.api as sm
Xd=sm.add_constant(np.log(A.depth.values)); 
def pillai(Yc):
    b=np.linalg.lstsq(Xd,Yc,rcond=None)[0]; res=Yc-Xd@b; E=res.T@res; Hm=Xd[:,1:]; 
    Yc0=Yc-Yc.mean(0); T=Yc0.T@Yc0; H=T-E; return np.trace(H@np.linalg.inv(H+E))
out['pillai_numpy']=float(pillai(Y)); out['pillai_R']=0.77152
# panel balances: compare to R compositions
d=load(); q=d[(d.D>0)&(d.B>0)&(d.R>0)&(d.NI>0)]
q[['D','B','R']].to_csv('r/panel_pos.csv',index=False)
json.dump(out,open('parity.json','w'),indent=1); print(out)
