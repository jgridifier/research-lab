import numpy as np
from scipy.optimize import minimize_scalar
def fu(phi,w): phi=np.asarray(phi,float); return 1+phi-(1+phi**w)**(1/w)
def fit_w(phi,y,lo=1.0001,hi=30):
    return minimize_scalar(lambda w: np.sum((y-fu(phi,w))**2),bounds=(lo,hi),method='bounded',options={'xatol':1e-6}).x
def fit_w_mae_grid(phi,y,res=0.01):
    g=np.round(np.arange(1+res,10+res,res),4); m=[np.mean(abs(y-fu(phi,w))) for w in g]; return float(g[int(np.argmin(m))])
def r2(y,f): return 1-np.sum((y-f)**2)/np.sum((y-y.mean())**2)
