import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=json.load(open('outputs/summary.json'))['mean']
fig,ax=plt.subplots(1,2,figsize=(10,3.8))
lab=['M: OT+prior\n+isotonic','B1 TF-IDF\ncosine','B3 popularity\nprior','B4 cosine\n×prior','N1 M on\nshuffled labels','N2 M on\nshuffled text']
val=[s['M_auprc'],s['B1_auprc'],s['B3_auprc'],s['B4_auprc'],s['N1_M_auprc'],s['N2_M_auprc']]
ax[0].bar(lab,val,color=['#1a73e8','#9aa0a6','#fbbc04','#f29900','#5f6368','#5f6368']); ax[0].axhline(s['base_rate'],ls='--',c='k',lw=.8); ax[0].text(5.4,s['base_rate']+.01,'base rate',ha='right',fontsize=8)
ax[0].set_ylabel('test AUPRC (5 seeds)'); ax[0].tick_params(axis='x',labelsize=7); ax[0].set_title('Link recovery: ATT&CK technique → 800-53 control',fontsize=9)
ax[1].bar(['M','B1 cosine'],[s['M_size'],s['B1_size']],color=['#1a73e8','#9aa0a6'])
for i,(z,f) in enumerate([(s['M_size'],s['M_fnr']),(s['B1_size'],s['B1_fnr'])]): ax[1].text(i,z+1,f'miss rate {f:.3f}',ha='center',fontsize=8)
ax[1].set_ylabel('mean controls per coverage set'); ax[1].set_title('Conformal risk control at α = 0.20 (target miss rate)',fontsize=9)
for a in ax:
    for sp in ['top','right']: a.spines[sp].set_visible(False)
plt.tight_layout(); plt.savefig('figures/c1_results.png',dpi=140)
