import sys, math, os, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '/root/viz3571/scripts')
from common import *
from style import *
from matplotlib.colors import LightSource
ds, vs = load_versions()
h0 = [d for d in ds if d['name'] == 'hits'][0]['offset']
R = ratios(vs, lo=h0, n=43)
DEC = 3.0
def sp(x): return 0.0 if x is None else max(0.0, 1 - math.log10(x) / DEC)
S = np.array([[sp(x) for x in r] for r in R])           # 0..1 speed
yrs = np.array([d.year + (d.timetuple().tm_yday - 1) / 366 for d in (v['ndate'] for v in vs)])
N = 43
th = np.linspace(0, 2 * np.pi, N + 1)
Sc = np.concatenate([S, S[:, :1]], axis=1)
RAD = 0.25 + 0.75 * Sc
GROW, SPIN = 300, 180
NF = GROW + SPIN
def draw(f, path):
    nshow = len(vs) if f >= GROW else max(2, int(len(vs) * (f + 1) / GROW))
    azim = -70 + 360 * f / NF
    fig = plt.figure(figsize=(10.8, 10.8), dpi=100)
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.86], projection='3d')
    ax.set_facecolor(BG); ax.set_axis_off()
    Z = np.repeat(yrs[:nshow, None], N + 1, axis=1)
    X = RAD[:nshow] * np.cos(th)[None, :]; Y = RAD[:nshow] * np.sin(th)[None, :]
    C = SEQ(Sc[:nshow] * 0.9 + 0.1)
    ax.plot_surface(X, Y, Z, facecolors=C, rstride=1, cstride=1, linewidth=0, antialiased=False, shade=True, lightsource=LightSource(azdeg=315 - azim, altdeg=35))
    r = RAD[nshow - 1]
    ax.plot(r * np.cos(th), r * np.sin(th), np.full(N + 1, yrs[nshow - 1]) + 0.03, color=ACCENT, lw=2.2)
    ra = math.radians(azim + 90); rx, ry = 1.3 * math.cos(ra), 1.3 * math.sin(ra)
    ax.plot([rx, rx], [ry, ry], [yrs[0], 2026.9], color=GRID, lw=0.8)
    for y in range(2013, 2027, 2):
        ax.plot([rx, rx * 1.03], [ry, ry * 1.03], [y, y], color=TXT2, lw=0.8)
        ax.text(rx * 1.08, ry * 1.08, y, f'{y}', color=TXT2, fontsize=9, ha='left', va='center')
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(2012.2, 2027.2)
    ax.set_box_aspect((1, 1, 1.45), zoom=1.12); ax.view_init(elev=24, azim=azim)
    v = vs[nshow - 1]
    ver = v['actual'] if v['version'] == 'master' else v['version']
    fig.text(0.05, 0.945, 'ClickHouse releases, 2012 to 2026, as a vase', fontsize=22, color=TXT, weight='bold')
    fig.text(0.05, 0.915, 'Height: release date. Angle: the 43 ClickBench hits queries.', fontsize=11.5, color=TXT2)
    fig.text(0.05, 0.893, 'Radius and color: speed relative to the fastest release, log scale. Wide and light is fast;', fontsize=11.5, color=TXT2)
    fig.text(0.05, 0.871, 'a groove to the core is a query that is 1000× slower or did not run.', fontsize=11.5, color=TXT2)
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
