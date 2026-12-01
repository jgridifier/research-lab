import sys, json, numpy as np, pandas as pd, subprocess
sys.path.insert(0, 'py'); import wsynpy as ws
W = pd.read_csv('out/weekly_panel.csv', index_col=0)
fc = [c for c in W if c.startswith('FT')]
X = np.log(W[fc].values.T + 1)
cd = ws.cleandat3(X)
np.savetxt('out/parity_cd_py.csv', cd, delimiter=',')
v, ts = ws.wpmf(cd, scale_min=2, scale_max_input=156)
m, ts2 = ws.wmf(cd, scale_min=2, scale_max_input=156)
R = r'''suppressMessages(library(wsyn)); W<-read.csv("out/weekly_panel.csv"); fc<-grep("^FT",names(W),value=TRUE)
X<-t(log(as.matrix(W[,fc])+1)); tt<-1:ncol(X); cd<-cleandat(X,tt,clev=3)$cdat
write.table(cd,"out/parity_cd_r.csv",sep=",",row.names=F,col.names=F)
w<-wpmf(cd,tt,scale.min=2,scale.max.input=156); v<-w$values
write.table(Re(v),"out/parity_wpmf_re.csv",sep=",",row.names=F,col.names=F); write.table(Im(v),"out/parity_wpmf_im.csv",sep=",",row.names=F,col.names=F)
m<-wmf(cd,tt,scale.min=2,scale.max.input=156)$values
write.table(Mod(m),"out/parity_wmf_mod.csv",sep=",",row.names=F,col.names=F)
write.table(w$timescales,"out/parity_ts.csv",sep=",",row.names=F,col.names=F)
st<-system.time(for(i in 1:20) wpmf(cd,tt,scale.min=2,scale.max.input=156)); cat(st[3]/20)'''
open('r/parity.R', 'w').write(R)
rt = float(subprocess.run(['/home/box/mamba/envs/rscout/bin/Rscript', 'r/parity.R'], capture_output=True, text=True).stdout.strip().split()[-1])
cdr = np.loadtxt('out/parity_cd_r.csv', delimiter=',')
vr = np.loadtxt('out/parity_wpmf_re.csv', delimiter=',', converters=lambda s: float(s) if s not in (b'NA', 'NA') else np.nan) + 1j * np.loadtxt('out/parity_wpmf_im.csv', delimiter=',', converters=lambda s: float(s) if s not in (b'NA', 'NA') else np.nan)
mr = np.loadtxt('out/parity_wmf_mod.csv', delimiter=',', converters=lambda s: float(s) if s not in (b'NA', 'NA') else np.nan)
tsr = np.loadtxt('out/parity_ts.csv')
import time
t0 = time.perf_counter(); [ws.wpmf(cd, scale_min=2, scale_max_input=156) for _ in range(20)]; pt = (time.perf_counter() - t0) / 20
res = dict(cleandat_maxabs=float(np.max(np.abs(cd - cdr))), timescales_maxabs=float(np.max(np.abs(ts - tsr))),
           wpmf_nan_pattern_equal=bool(np.array_equal(np.isnan(v), np.isnan(vr))),
           wpmf_maxabs=float(np.nanmax(np.abs(v - vr))), wmf_mod_maxabs=float(np.nanmax(np.abs(np.abs(m) - mr))),
           r_sec_per_wpmf=rt, py_sec_per_wpmf=pt, speedup=rt / pt, shape=list(v.shape))
print(res); json.dump(res, open('out/parity.json', 'w'), indent=1)
