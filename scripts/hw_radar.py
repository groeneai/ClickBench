import sys, math, json, numpy as np
sys.path.insert(0, '/root/viz3571/scripts')
from common import *
from style import *
hw = json.load(open(f'{D}/hardware.json'))
by = {}
for h in hw: by.setdefault(h['machine'], h)
REF = 'AWS c5a.24xlarge'
GEN = [('AWS c6a.48xlarge', 'c6a.48xlarge, Zen 3'), ('AWS c7a.48xlarge', 'c7a.48xlarge, Zen 4'), ('AWS c8a.48xlarge', 'c8a.48xlarge, Zen 5')]
COL = ['#338ced', '#00a888', ACCENT]
N = 43
th = np.linspace(0, 2 * np.pi, N, endpoint=False); thc = np.append(th, th[0])
def sp(a, b):  # speedup of b over a
    return [(0.01 + x) / (0.01 + y) if x is not None and y is not None else np.nan for x, y in zip(a, b)]
ref = by[REF]['hot']
fig = plt.figure(figsize=(20, 10.5), dpi=120)
ax = fig.add_axes([0.04, 0.07, 0.42, 0.76], projection='polar')
LO, HI = math.log2(0.5), math.log2(16)
def rr(x): return (math.log2(x) - LO) / (HI - LO)
for a_ in (ax,):
    a_.set_theta_offset(np.pi / 2); a_.set_theta_direction(-1); a_.set_facecolor(BG)
    a_.set_xticks(th); a_.set_xticklabels([f'Q{q}' for q in range(N)], fontsize=8, color=TXT2)
    a_.grid(color=GRID, lw=0.6); a_.spines['polar'].set_color(GRID)
ax.set_ylim(0, 1); ax.set_yticks([rr(x) for x in (0.5, 1, 2, 4, 8, 16)]); ax.set_yticklabels([])
for x in (0.5, 2, 4, 8, 16):
    ax.text(np.deg2rad(-3), rr(x) - 0.01, f'×{x:g}', fontsize=8, color=TXT2, ha='right', va='top')
ax.plot(thc, [rr(1)] * (N + 1), color=TXT, lw=1.6, ls='--')
stats = []
for (m, lab), c in zip(GEN, COL):
    s = sp(ref, by[m]['hot'])
    r = [rr(min(max(x, 0.5), 16)) for x in s]
    g0 = math.exp(np.nanmean(np.log(s)))
    ax.plot(thc, r + r[:1], color=c, lw=2.0, label=f'{lab}: geomean ×{g0:.2f}')
    ax.fill(thc, r + r[:1], color=c, alpha=0.06)
    g = math.exp(np.nanmean(np.log(s))); stats.append((lab, g))
ax.plot([], [], color=TXT, lw=1.6, ls='--', label='c5a.24xlarge, Zen 2: ×1')
leg = ax.legend(loc='lower left', bbox_to_anchor=(-0.16, -0.1), frameon=False, fontsize=11, labelcolor=TXT, ncol=1)
fig.text(0.03, 0.95, 'Four generations of AMD EPYC on AWS', fontsize=20, color=TXT, weight='bold')
fig.text(0.03, 0.92, 'Speed-up of each ClickBench query over c5a.24xlarge (Zen 2, the dashed circle), log radius.', fontsize=11.5, color=TXT2)
fig.text(0.03, 0.90, 'Hot runs, the hardware benchmark (ClickHouse on each machine).', fontsize=11.5, color=TXT2)
# percentiles over all machines
bx = fig.add_axes([0.54, 0.07, 0.42, 0.76], projection='polar')
bx.set_theta_offset(np.pi / 2); bx.set_theta_direction(-1); bx.set_facecolor(BG)
bx.set_xticks(th); bx.set_xticklabels([f'Q{q}' for q in range(N)], fontsize=8, color=TXT2)
bx.grid(color=GRID, lw=0.6); bx.spines['polar'].set_color(GRID)
full = [h for h in hw if all(x is not None for x in h['hot'])]
best = [min(h['hot'][q] for h in full) for q in range(N)]
Rm = np.array([[(0.01 + h['hot'][q]) / (0.01 + best[q]) for q in range(N)] for h in full])
DEC = 4
def r2(x): return 1 - np.log10(np.clip(x, 1, 10 ** DEC)) / DEC
P = {p: np.percentile(Rm, p, axis=0) for p in (10, 25, 50, 75, 90)}
bx.set_ylim(0, 1); bx.set_yticks([r2(10 ** k) for k in range(DEC + 1)]); bx.set_yticklabels([])
for k in range(1, DEC + 1):
    bx.text(np.deg2rad(-3), r2(10 ** k) - 0.01, f'{10 ** k:g}× slower', fontsize=8, color=TXT2, ha='right', va='top')
def ring(v): v = list(r2(v)); return v + v[:1]
bx.fill_between(thc, ring(P[90]), ring(P[10]), color='#1757ac', alpha=0.35, lw=0, label='p10 to p90')
bx.fill_between(thc, ring(P[75]), ring(P[25]), color='#338ced', alpha=0.45, lw=0, label='p25 to p75')
bx.plot(thc, ring(P[50]), color=TXT, lw=1.8, label='median machine')
fast = by['AWS c8a.48xlarge']['hot']
bx.plot(thc, ring(np.array([(0.01 + fast[q]) / (0.01 + best[q]) for q in range(N)])), color=ACCENT, lw=1.6, label='c8a.48xlarge')
bx.legend(loc='lower left', bbox_to_anchor=(-0.16, -0.1), frameon=False, fontsize=11, labelcolor=TXT)
fig.text(0.53, 0.95, f'All {len(full)} machines of the hardware benchmark at once', fontsize=20, color=TXT, weight='bold')
fig.text(0.53, 0.92, 'Time of each query relative to the fastest machine for it (the outer circle), log radius.', fontsize=11.5, color=TXT2)
fig.text(0.53, 0.90, 'Bands: percentiles over the machines that ran all 43 queries. Hot runs.', fontsize=11.5, color=TXT2)
fig.savefig('/root/viz3571/out/hardware-radar.png')
print(stats, len(full))
