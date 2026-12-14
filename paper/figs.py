"""Paper v3 figures, every value read from experiments/. Palette: dataviz default categorical slots, validated."""
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from di3 import EXP
from di3.engine import data
C = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac']; INK, INK2, GRID = '#191919', '#666666', '#e5e5e5'
plt.rcParams.update({'font.size': 8, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .6,
                     'axes.axisbelow': True, 'legend.frameon': False, 'lines.linewidth': 2, 'savefig.bbox': 'tight'})
S = lambda n: json.load(open(EXP / n / 'summary.json'))
OUT = 'paper/figs/'

# F1 forest plot of LOSO RMSE change vs v2.1 baseline
names = [('ref_xgboost', 'XGBoost, same inputs'), ('p3_no_surface', 'GP without texture inputs'), ('p3_laan', 'Laan mean + GP'),
         ('p3_hetero', 'Per fluid noise GP'), ('p2_imgdesc', 'Measured SEM (thumbnails)'), ('p2_imgdesc_tif', 'Measured SEM (TIFF)'),
         ('p2_imgdesc_hetero', 'Measured SEM + per fluid noise'), ('p1_energy_theta', 'Energy balance mean with angle'),
         ('p4_cfd_mean', 'CFD prior + GP'), ('p4_cfd_feature', 'CFD as GP input')]
fig, ax = plt.subplots(figsize=(4.6, 3.2))
for i, (n, lab) in enumerate(names[::-1]):
    v = S(n)['vs_baseline']; d, (lo, hi) = v['delta'] * 1e3, np.array(v['ci95']) * 1e3; sig = lo > 0 or hi < 0
    ax.plot([lo, hi], [i, i], color=C[1] if sig else C[0], lw=2, solid_capstyle='round'); ax.plot(d, i, 'o', ms=6, color=C[1] if sig else C[0], mec='white', mew=1.5)
ax.axvline(0, color=INK2, lw=1); ax.set_yticks(range(len(names))); ax.set_yticklabels([l for _, l in names[::-1]]); ax.grid(axis='y', visible=False)
ax.set_xlabel('Change in LOSO RMSE vs v2.1 GP (x10$^{-3}$), 95% surface bootstrap'); fig.savefig(OUT + 'f1_forest.pdf')

# F2 coverage by fluid, nominal vs per fluid calibration (baseline GP)
c = json.load(open(EXP / 'p3_gp_numpy' / 'calibration.json')); fl = ['0', '20', '60', '78', '91']
fig, axs = plt.subplots(1, 2, figsize=(5.6, 2.3), sharey=True)
for ax, key, title in zip(axs, ['loso_cov_by_fluid', 'refh_cov_by_fluid'], ['Unseen textured surfaces (LOSO)', 'Smooth plate REF-H']):
    x = np.arange(5)
    for j, (m, lab) in enumerate([('nominal', 'Nominal GP interval'), ('fluid', 'Per fluid nested calibration')]):
        ax.bar(x + (j - .5) * .38, [100 * c[m][key][f] for f in fl], .36, color=C[j], label=lab)
    ax.axhline(90, color=INK2, lw=1, ls='--'); ax.set_xticks(x); ax.set_xticklabels([f + '%' for f in fl]); ax.set_title(title, fontsize=8, color=INK)
    ax.set_xlabel('Glycerol (wt%)'); ax.grid(axis='x', visible=False)
axs[0].set_ylabel('90% interval coverage (%)'); fig.legend(*axs[0].get_legend_handles_labels(), loc='upper center', ncol=2, fontsize=7, bbox_to_anchor=(.5, 1.07)); fig.savefig(OUT + 'f2_coverage.pdf')

# F3 CFD (simulated) vs measured condition means
t, r = data(); cfd = pd.read_csv(EXP / 'p4_cfd' / 'cfd_runs.csv').dropna()
ref = cfd[cfd.theta == 117.8].set_index(['gly', 'We']).beta_cfd  # same splash artifact rule as di3/cfd_prior.py
cfd = cfd[cfd.beta_cfd <= 1.05 * ref.reindex(pd.MultiIndex.from_frame(cfd[['gly', 'We']])).values]
fig, axs = plt.subplots(1, 2, figsize=(5.6, 2.5), sharey=True)
for ax, (d, th, title) in zip(axs, [(t, 160., 'Textured, CFD at 160 deg'), (r, 117.8, 'REF-H, CFD at 117.8 deg')]):
    m = d.groupby(['gly', 'condition']).agg(We=('We', 'mean'), beta=('beta', 'mean')).reset_index()
    for k, g in enumerate([0, 20, 60, 78, 91]):
        q = cfd[(cfd.gly == g) & (cfd.theta == th)].sort_values('We'); mm = m[m.gly == g]
        ax.plot(mm.We, mm.beta, 'o', ms=3, color=C[k], alpha=.5, mec='none')
        ax.plot(q.We, q.beta_cfd, '-', color=C[k], label=f'{g} wt%')
    ax.set_xscale('log'); ax.set_xlabel('We'); ax.set_title(title, fontsize=8, color=INK)
axs[0].set_ylabel(r'$\beta_{max}$'); axs[1].legend(fontsize=7, loc='upper left', title='lines: CFD, dots: measured', title_fontsize=6.5)
fig.savefig(OUT + 'f3_cfd.pdf')

# F4 active learning replay
a = json.load(open(EXP / 'p4_active_learning' / 'surface_replay.json'))
fig, ax = plt.subplots(figsize=(3.4, 2.4))
for k, (s, lab) in enumerate([('random', 'Random'), ('max_variance', 'Max variance'), ('ivr', 'Integrated variance reduction')]):
    y = a['mean_curve'][s]; ax.plot(range(3, 3 + len(y)), y, '-o', ms=4, color=C[k], label=lab, mec='white')
ax.set_xlabel('Training surfaces'); ax.set_ylabel('RMSE on 2 held out surfaces'); ax.legend(fontsize=7); fig.savefig(OUT + 'f4_active.pdf')
print('ok')
