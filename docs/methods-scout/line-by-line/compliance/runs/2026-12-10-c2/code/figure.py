import json, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); s = json.load(open(os.path.join(R, 'outputs', 'summary.json')))
os.makedirs(os.path.join(R, 'figures'), exist_ok=True)
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
# (a) test macro-F1 by method
t = s['test']; ks = list(t); ax[0].barh(ks, [t[k]['macroF1'] for k in ks], color=['#9aa0a6'] * 3 + ['#4285f4'] * 4); ax[0].invert_yaxis()
ax[0].set_xlabel('test macro-F1 (ContractNLI, 2,091 pairs)'); ax[0].set_title('(a) Real judges vs fusion')
# (b) simulation gain vs rho
for kind, ls in (('equal', '-'), ('strong+weak', '--')):
    for k, c in ((3, '#4285f4'), (5, '#ea4335')):
        cells = [x for x in s['sim'] if x['kind'] == kind and x['K'] == k]
        if kind == 'equal':
            for a, mk in ((0.6, 'o'), (0.7, 's'), (0.8, '^')):
                cc = [x for x in cells if x['acc'] == a]; ax[1].plot([x['rho'] for x in cc], [x['gain'] for x in cc], ls, marker=mk, color=c, alpha=.7, label=f'K={k}, acc={a}')
        else:
            ax[1].plot([x['rho'] for x in cells], [x['gain'] for x in cells], ls, marker='D', color=c, label=f'K={k}, 0.85+0.65s')
ax[1].axhline(0, color='k', lw=.6); ax[1].axhline(0.02, color='gray', ls=':', lw=.8); ax[1].set_xlabel('judge error correlation ρ'); ax[1].set_ylabel('macro-F1 gain over best single judge')
ax[1].set_title('(b) Simulated judges: fusion gain vs correlation'); ax[1].legend(fontsize=6.5, ncol=2)
# (c) PPI
b = s['PPI']['by_n']; ns = sorted(b, key=int)
ax[2].plot([int(n) for n in ns], [b[n]['width_classical'] for n in ns], 'o-', color='#9aa0a6', label='classical (audit only)')
ax[2].plot([int(n) for n in ns], [b[n]['width_ppi'] for n in ns], 'o-', color='#4285f4', label='PPI')
ax[2].plot([int(n) for n in ns], [b[n]['width_ppi++'] for n in ns], 'o--', color='#34a853', label='PPI++')
for n in ns: ax[2].annotate(f"cov {b[n]['cov_ppi']:.2f}", (int(n), b[n]['width_ppi']), fontsize=7, xytext=(3, -10), textcoords='offset points')
ax[2].set_xlabel('audit size n'); ax[2].set_ylabel('mean 90% CI width'); ax[2].set_title('(c) Share supported: PPI vs classical'); ax[2].legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(R, 'figures', 'c2_results.png'), dpi=130)
