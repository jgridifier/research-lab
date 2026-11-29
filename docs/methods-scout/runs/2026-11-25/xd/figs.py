"""Card figures (2026-11-25 XD). SYNTHETIC Corning-like mock, seed 20261113. Aggregated fitted structure only."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, os, json
from matplotlib.patches import Ellipse
import xd_core as X, q2data as Q
OUT = '../../../fig/2026-11-25'; os.makedirs(OUT, exist_ok=True)
book = 'Corning_mock'; d = Q.load(book); F = np.load(f'fit_{book}_20261113.npz'); cc = d['mask'].all(1)
ix = [d['D'] - 2, d['D'] - 1]; lab = [f"FY{d['years'][i + 1]} change in log spend" for i in ix]
pm, _, _ = X.posterior(d['data'], F['a'], F['m'], F['V'])
def ell(ax, a, m, V, col):
    for w, mu, C in zip(a, m, V):
        C2 = C[np.ix_(ix, ix)]; ev, U = np.linalg.eigh(C2); ang = np.degrees(np.arctan2(U[1, 1], U[0, 1]))
        for k in (1, 2):
            ax.add_patch(Ellipse(mu[ix], 2 * k * np.sqrt(ev[1]), 2 * k * np.sqrt(ev[0]), angle=ang, fill=False, lw=1.4 if k == 1 else 0.7, color=col, alpha=min(1, 0.35 + w)))
lim = (-0.6, 0.6)
for name, pts, a, m, V, col, title in [
    ('xd_std.png', d['x'][cc][:, ix], F['ga'], F['gmu'], F['gV'], '#b26b00', f"Usual: Gaussian mixture on the noisy changes (K = {len(F['ga'])})"),
    ('xd_xd.png', pm[cc][:, ix], F['a'], F['m'], F['V'], '#00796b', f"XD: noise-free components + denoised points (K = {len(F['a'])})")]:
    fig, ax = plt.subplots(figsize=(5.2, 4.6), dpi=150)
    ax.scatter(pts[:, 0], pts[:, 1], s=4, alpha=0.35, color='#555')
    ell(ax, a, m, V, col); ax.set_xlim(lim); ax.set_ylim(lim); ax.axhline(0, lw=0.5, color='#aaa'); ax.axvline(0, lw=0.5, color='#aaa')
    ax.set_xlabel(lab[0]); ax.set_ylabel(lab[1]); ax.set_title(title, fontsize=9); ax.text(0.01, 0.01, 'SYNTHETIC mock (Corning-like), 1σ and 2σ ellipses', transform=ax.transAxes, fontsize=7, color='#777')
    fig.tight_layout(); fig.savefig(f'{OUT}/{name}'); plt.close(fig)
print('ok')
