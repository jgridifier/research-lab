import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
s=json.load(open('outputs/summary.json')); pk=s['per_kind']; kinds=['transposition','sign_flip','scale_x1000','dropped_child']
cols=[('hit','W1 reconciliation','#1a73e8'),('b0_exp','B0 random (exp.)','#9aa0a6'),('b1','B1 largest in worst eq.','#fbbc04'),('b2','B2 Isolation Forest','#ea4335'),('n2','N2 scrambled links','#5f6368')]
x=np.arange(4); w=0.16; fig,ax=plt.subplots(figsize=(9,4.2))
for i,(k,l,c) in enumerate(cols): ax.bar(x+(i-2)*w,[pk[t][k] for t in kinds],w,label=l,color=c)
ax.plot(x,[s['acc_identifiable_by_kind'][t] for t in kinds],'D',color='#188038',label='W1, identifiable cases only')
ax.axhline(0.8,ls='--',color='k',lw=.8); ax.text(3.45,0.81,'C1 = 0.80',fontsize=8,ha='right')
ax.set_xticks(x,kinds); ax.set_ylabel('top-1 localisation accuracy'); ax.set_ylim(0,1.12); ax.legend(fontsize=8,ncol=3,loc='upper left',frameon=False)
ax.set_title('W1: which line is wrong? Oct 2026 SEC FS&N, 25,123 planted single errors',fontsize=10)
for sp in ['top','right']: ax.spines[sp].set_visible(False)
plt.tight_layout(); plt.savefig('figures/localisation.png',dpi=140)
