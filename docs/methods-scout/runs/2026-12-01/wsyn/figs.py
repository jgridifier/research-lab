import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
OUT = 'rl/docs/methods-scout/fig/2026-12-01/'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'font.family': 'DejaVu Sans'})
W = pd.read_csv('out/weekly_panel.csv', index_col=0, parse_dates=True)
rc = pd.read_csv('out/a1_rollcorr.csv', index_col=0, parse_dates=True)
a1 = json.load(open('out/a1.json'))
def shade(ax):
    ax.axvspan(pd.Timestamp('2020-03-01'), pd.Timestamp('2020-06-30'), color='#f4b400', alpha=0.25, lw=0)
# 1 standard
fig, ax = plt.subplots(figsize=(7, 3.4), dpi=150)
ax.plot(rc.index, rc.rollcorr, color='#5f6368', lw=1.4, label='26-week mean pairwise correlation (12 fails series, weekly log changes)')
ax.plot(rc.index, rc.null_q95_pointwise, color='#d93025', lw=0.9, ls='--', label='95% of circular-shift null (1,000)')
shade(ax); ax.set_ylabel('mean pairwise r'); ax.set_ylim(-0.05, 0.3)
ax.set_title('Usual view: rolling correlation of weekly changes\n2020 stress (shaded) is not the peak; max is March 2025', fontsize=10, loc='left')
ax.legend(fontsize=7.5, frameon=False, loc='upper left'); fig.tight_layout(); fig.savefig(OUT + 'wsyn_std_rollcorr.png'); plt.close(fig)
# 2 wpmf map
v = np.load('out/a1_wpmf_full.npy'); ts = np.load('out/a1_ts.npy')
fig, ax = plt.subplots(figsize=(7, 3.4), dpi=150)
X = mdates.date2num(W.index.to_pydatetime())
pc = ax.pcolormesh(X, ts, np.abs(v).T, shading='nearest', cmap='viridis', vmin=0, vmax=1)
ax.set_yscale('log'); ax.set_yticks([4, 12, 52, 156]); ax.set_yticklabels(['4', '12', '52', '156'])
ax.xaxis_date(); ax.set_ylabel('timescale (weeks)')
for y in (12, 52): ax.axhline(y, color='w', lw=0.6, ls=':')
ax.axvline(mdates.date2num(pd.Timestamp('2020-03-18').to_pydatetime()), color='#f4b400', lw=1)
cb = fig.colorbar(pc, ax=ax, pad=0.01); cb.set_label('|phasor mean field|  (chance ≈ 0.26)')
ax.set_title('Wavelet phasor mean field: synchrony of 12 fails series by timescale\n12–52-week band reaches 0.89 in Mar–Jun 2020 (null 95%: 0.36)', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUT + 'wsyn_wpmf_map.png'); plt.close(fig)
# 3 band timeline
tl = pd.read_csv('out/a1_band_timeline.csv', index_col=0, parse_dates=True)
fig, ax = plt.subplots(figsize=(7, 3.2), dpi=150)
cols = {'short_4_12w': ('#1a73e8', '4–12 wk'), 'medium_12_52w': ('#188038', '12–52 wk'), 'long_52_156w': ('#9334e6', '52–156 wk')}
for k, (c, lab) in cols.items():
    ax.plot(tl.index, tl[k], color=c, lw=1.3, label=f"{lab} (time-avg {a1['wpmf']['full'][k]['obs']:.2f}; null 95% {a1['wpmf']['full'][k]['null_q95']:.2f})")
shade(ax); ax.axhline(0.2558, color='#5f6368', ls=':', lw=0.8); ax.text(tl.index[5], 0.20, 'chance level for 12 series ≈ 0.26', fontsize=7.5, color='#5f6368')
ax.set_ylim(0, 1); ax.set_ylabel('band-mean |phasor mean field|'); ax.legend(fontsize=7.5, frameon=False, loc='upper left', ncol=1)
ax.set_title('Fails synchrony by band through time (computed)', fontsize=10, loc='left'); fig.tight_layout(); fig.savefig(OUT + 'wsyn_band_timeline.png'); plt.close(fig)
# 4 networks
net = json.load(open('out/a4_net.json')); nodes = net['nodes']
lab = {'FTD_USTET': 'UST d', 'FTD_UST': 'TIPS d', 'FTD_FGEM': 'Agy d', 'FTD_FGM': 'MBS d', 'FTD_OM': 'oMBS d', 'FTD_CS': 'Corp d',
       'FTR_USTET': 'UST r', 'FTR_UST': 'TIPS r', 'FTR_FGEM': 'Agy r', 'FTR_FGM': 'MBS r', 'FTR_OM': 'oMBS r', 'FTR_CS': 'Corp r',
       'TRI_T': 'TP Tsy', 'TRI_AG': 'TP Agy', 'TRI_CORD': 'TP Corp', 'TRI_O': 'TP Oth'}
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.9), dpi=150)
ang = np.linspace(0, 2 * np.pi, len(nodes), endpoint=False); P = np.c_[np.cos(ang), np.sin(ang)]
pal = ['#1a73e8', '#188038', '#9334e6', '#e37400', '#d93025']
for ax, (b, t) in zip(axs, [('short_4_12w', '4–12 weeks'), ('medium_12_52w', '12–52 weeks'), ('long_52_156w', '52–156 weeks')]):
    A = np.array([[np.nan if x in ('NA', None) else x for x in r] for r in net[b]['adj']], dtype=float); A = np.nan_to_num(A); mem = net[b]['membership']
    thr = np.quantile(A[np.triu_indices(len(nodes), 1)], 0.8)
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if A[i, j] >= thr: ax.plot(*P[[i, j]].T, color='#9aa0a6', lw=0.6 + 2 * A[i, j], alpha=0.6, zorder=1)
    for i, nd in enumerate(nodes):
        ax.scatter(*P[i], s=260, color=pal[(mem[i] - 1) % 5], zorder=2, edgecolor='w', marker='s' if nd.startswith('TRI') else 'o')
        ax.text(P[i, 0] * 1.28, P[i, 1] * 1.28, lab[nd], ha='center', va='center', fontsize=7)
    ax.set_title(f"{t}  (modularity {net[b]['modularity']:.2f})", fontsize=9.5); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.axis('off'); ax.set_aspect('equal')
fig.suptitle('Synchrony networks by timescale (wsyn ReXWT + modularity; colour = module; squares = tri-party volume; edges = top 20%)', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'wsyn_networks.png'); plt.close(fig)
print('ok')
