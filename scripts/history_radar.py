import sys, math, os, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '/root/viz3571/scripts')
from common import *
from style import *
ds, vs = load_versions()
h0 = [d for d in ds if d['name'] == 'hits'][0]['offset']
R = ratios(vs, lo=h0, n=43)
DEC = 3.0  # decades on the radius
def rad(x): return 0.0 if x is None else max(0.0, 1 - math.log10(x) / DEC)
Rr = np.array([[rad(x) for x in r] for r in R])
geo = np.array([geomean(r) for r in R])
dates = [v['ndate'] for v in vs]
yrs = np.array([d.year + (d.timetuple().tm_yday - 1) / 366 for d in dates])
t0, t1 = yrs.min(), yrs.max()
N = 43
theta = np.linspace(0, 2 * np.pi, N, endpoint=False)
thc = np.append(theta, theta[0])
TWEEN = int(os.environ.get('TWEEN', 4))
frames = []
for i in range(len(vs) - 1):
    for k in range(TWEEN):
        frames.append((i, k / TWEEN))
frames += [(len(vs) - 1, 0.0)] * 75
def col(y): return SEQ((y - t0) / (t1 - t0) * 0.85 + 0.15)
def draw(fi, path):
    i, a = frames[fi]
    j = min(i + 1, len(vs) - 1)
    cur = Rr[i] * (1 - a) + Rr[j] * a
    fig = plt.figure(figsize=(16, 9), dpi=120)
    ax = fig.add_axes([0.02, 0.06, 0.52, 0.86], projection='polar')
    ax.set_facecolor(BG); ax.set_theta_offset(np.pi / 2); ax.set_theta_direction(-1)
    ax.set_ylim(0, 1.0); ax.set_yticks([0, 1/3, 2/3, 1]); ax.set_yticklabels([])
    ax.set_xticks(theta); ax.set_xticklabels([f'Q{q}' for q in range(N)], fontsize=8, color=TXT2)
    ax.grid(color=GRID, lw=0.6); ax.spines['polar'].set_color(GRID)
    for rr, lab in [(2/3, '10× slower'), (1/3, '100× slower')]:
        ax.text(np.deg2rad(-4), rr - 0.01, lab, fontsize=8, color=TXT2, ha='right', va='top')
    lo = max(0, i - 60)
    for p in range(lo, i + 1):
        age = (i - p + a) / 60
        alpha = max(0.0, 0.55 * (1 - age)) ** 1.3
        if alpha < 0.02: continue
        ax.plot(thc, np.append(Rr[p], Rr[p][0]), color=col(yrs[p]), lw=0.9, alpha=alpha)
    ax.fill(thc, np.append(cur, cur[0]), color=ACCENT, alpha=0.16, lw=0)
    ax.plot(thc, np.append(cur, cur[0]), color=ACCENT, lw=2.2)
    v = vs[i] if a < 0.5 else vs[j]
    ver = v['actual'] if v['version'] == 'master' else v['version']
    fig.text(0.57, 0.86, 'ClickHouse, 2012 to 2026', fontsize=26, color=TXT, weight='bold')
    fig.text(0.57, 0.815, 'ClickBench hits: 43 queries, hot runs, one machine (c7a.4xlarge), 207 releases.', fontsize=10.5, color=TXT2)
    fig.text(0.57, 0.79, 'Radius: speed of each query relative to its fastest release, log scale.', fontsize=11, color=TXT2)
    fig.text(0.57, 0.765, 'The center is 1000× slower, or the query did not run on that release.', fontsize=11, color=TXT2)
    fig.text(0.57, 0.66, ver + (' (master)' if v['version'] == 'master' else ''), fontsize=34, color=ACCENT, weight='bold')
    fig.text(0.57, 0.61, v['ndate'].strftime('%B %Y'), fontsize=20, color=TXT)
    g = geo[i] * (1 - a) + geo[j] * a
    nq = sum(x is not None for x in R[i])
    fig.text(0.57, 0.565, f'geomean: {g:.1f}× the time of the fastest release, {nq}/43 queries run', fontsize=13, color=TXT2)
    # timeline
    tx = fig.add_axes([0.6, 0.12, 0.36, 0.36])
    tx.set_facecolor(BG)
    for s in ['top', 'right']: tx.spines[s].set_visible(False)
    tx.spines['left'].set_color(GRID); tx.spines['bottom'].set_color(GRID)
    tx.set_yscale('log'); tx.set_ylim(1, 60); tx.set_xlim(t0 - 0.2, t1 + 0.2)
    tx.set_yticks([1, 2, 5, 10, 20, 50]); tx.set_yticklabels(['×1', '×2', '×5', '×10', '×20', '×50'])
    tx.minorticks_off()
    tx.plot(yrs, geo, color=GRID, lw=1.2)
    tx.plot(yrs[:i + 1], geo[:i + 1], color=TXT2, lw=1.6)
    ty = yrs[i] * (1 - a) + yrs[j] * a
    tx.scatter([ty], [g], s=70, color=ACCENT, zorder=5, edgecolor=BG, linewidth=2)
    tx.set_title('geomean time relative to the fastest release (lower is better)', fontsize=11, color=TXT2, loc='left')
    tx.grid(axis='y', color=GRID, lw=0.5)
    fig.savefig(path); plt.close(fig)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    only = os.environ.get('ONLY')
    idx = [int(only)] if only else range(len(frames))
    with Pool(14) as p:
        p.starmap(draw, [(f, f'{out}/f{f:05d}.png') for f in idx])
    print(len(frames), 'frames')
