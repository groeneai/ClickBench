import sys, math, os, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '/root/viz3571/scripts')
from common import *
from style import *
from mpl_toolkits.mplot3d.art3d import Line3DCollection
ds, vs = load_versions()
h0 = [d for d in ds if d['name'] == 'hits'][0]['offset']
R = ratios(vs, lo=h0, n=43)
DEC = 3.0
def rad(x): return np.nan if x is None else 0.2 + 0.8 * max(0.0, 1 - math.log10(x) / DEC)
Rr = np.array([[rad(x) for x in r] for r in R])
yrs = np.array([d.year + (d.timetuple().tm_yday - 1) / 366 for d in (v['ndate'] for v in vs)])
N = 43
th = np.linspace(0, 2 * np.pi, N, endpoint=False)
segs, cols, ring_of = [], [], []
for i in range(len(vs)):
    for q in range(N):
        a, b = Rr[i][q], Rr[i][(q + 1) % N]
        if np.isnan(a) or np.isnan(b): continue
        p0 = (a * np.cos(th[q]), a * np.sin(th[q]), yrs[i]); p1 = (b * np.cos(th[(q + 1) % N]), b * np.sin(th[(q + 1) % N]), yrs[i])
        segs.append((p0, p1)); cols.append(SEQ(((a + b) / 2 - 0.2) / 0.8 * 0.92 + 0.08)); ring_of.append(i)
segs = np.array(segs); cols = np.array(cols); ring_of = np.array(ring_of)
GROW, SPIN = 330, 150
NF = GROW + SPIN
def draw(f, path):
    nshow = len(vs) if f >= GROW else max(1, int(len(vs) * (f + 1) / GROW))
    azim = -60 + 360 * f / NF
    fig = plt.figure(figsize=(10.8, 10.8), dpi=100)
    ax = fig.add_axes([-0.12, -0.08, 1.24, 1.16], projection='3d')
    ax.set_facecolor(BG); ax.set_axis_off()
    m = ring_of < nshow
    lc = Line3DCollection(segs[m], colors=cols[m], linewidths=0.9, alpha=0.9)
    ax.add_collection3d(lc)
    cur = nshow - 1
    r = Rr[cur]; ok = ~np.isnan(r)
    xs = np.append((r * np.cos(th))[ok], (r * np.cos(th))[ok][:1]); ys = np.append((r * np.sin(th))[ok], (r * np.sin(th))[ok][:1])
    ax.plot(xs, ys, np.full(len(xs), yrs[cur]), color=ACCENT, lw=2.0)
    ax.plot([0, 0], [0, 0], [yrs[0], 2027.2], color=GRID, lw=0.8)
    for y in range(2013, 2027, 2):
        ax.text(0, 0, y, f'{y}', color=TXT2, fontsize=9, ha='center')
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(2012, 2027.5)
    ax.set_box_aspect((1, 1, 1.55)); ax.view_init(elev=14, azim=azim)
    v = vs[cur]
    ver = v['actual'] if v['version'] == 'master' else v['version']
    fig.text(0.05, 0.94, 'ClickHouse releases as a cylinder', fontsize=22, color=TXT, weight='bold')
    fig.text(0.05, 0.91, 'One ring per release, bottom 2012, top 2026. Angle: the 43 ClickBench hits queries.', fontsize=11, color=TXT2)
    fig.text(0.05, 0.89, 'Radius and color: speed relative to the fastest release (log scale, outer and lighter is faster).', fontsize=11, color=TXT2)
    fig.text(0.05, 0.06, ver, fontsize=24, color=ACCENT, weight='bold')
    fig.text(0.05, 0.035, v['ndate'].strftime('%B %Y'), fontsize=13, color=TXT)
    fig.savefig(path); plt.close(fig)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    only = os.environ.get('ONLY')
    idx = [int(x) for x in only.split(',')] if only else range(NF)
    with Pool(14) as p:
        p.starmap(draw, [(f, f'{out}/f{f:05d}.png') for f in idx])
    print(NF, 'frames')
