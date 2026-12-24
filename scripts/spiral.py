import sys, math, os, json, datetime, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '/root/viz3571/scripts')
from style import *
D = json.load(open('/root/viz3571/data/cloud_daily.json'))
START = datetime.date(2024, 10, 7)
PROV = [('ClickHouse ☁️ (aws)|32GiB', 'AWS'), ('ClickHouse ☁️ (gcp)|32GiB', 'GCP'), ('ClickHouse ☁️ (azure)|32GiB', 'Azure')]
LMAX, LMIN = math.log(4.0), math.log(1.1)
def rad(x): return 0.1 + 0.9 * (LMAX - math.log(min(max(x, 1.1), 4.0))) / (LMAX - LMIN)
S = []
for k, lab in PROV:
    d = D[k]
    days = [datetime.date.fromisoformat(x) for x in d['days']]
    keep = [i for i, x in enumerate(days) if x >= START]
    days = [days[i] for i in keep]; g = np.array([d['geo'][i] for i in keep])
    gs = np.array([np.median(g[max(0, i - 3): i + 4]) for i in range(len(g))])
    S.append(dict(lab=lab, days=days, gs=gs, r=np.array([rad(x) for x in gs]),
                  ang=np.array([2 * np.pi * (x.timetuple().tm_yday - 1) / 366 for x in days])))
T0 = START; T1 = max(s['days'][-1] for s in S)
NDAYS = (T1 - T0).days + 1
STEP = 2
NF = NDAYS // STEP + 1 + 90
def ycol(dd): return SEQ(0.3 + 0.7 * (dd - T0).days / NDAYS)
def draw(f, path):
    now = min(T1, T0 + datetime.timedelta(days=(f + 1) * STEP))
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.text(0.04, 0.93, 'ClickHouse Cloud, performance spirals', fontsize=26, color=TXT, weight='bold')
    fig.text(0.04, 0.895, 'ClickBench every day on a 32 GiB service on each cloud. Angle: day of the year. Radius: geomean time of the 43 queries relative to the', fontsize=12.5, color=TXT2)
    fig.text(0.04, 0.87, "service's best day, log scale, outer is faster (median of 7 days). The services upgrade themselves, so the spirals follow the releases.", fontsize=12.5, color=TXT2)
    for pi, s in enumerate(S):
        ax = fig.add_axes([0.035 + pi * 0.33, 0.1, 0.27, 0.72], projection='polar')
        ax.set_facecolor(BG); ax.set_theta_offset(np.pi / 2); ax.set_theta_direction(-1); ax.set_ylim(0, 1)
        rt = [1.25, 1.5, 2, 3]
        ax.set_yticks([rad(x) for x in rt]); ax.set_yticklabels([])
        for x in rt: ax.text(np.deg2rad(-3), rad(x) + 0.005, f'×{x:g}', fontsize=8.5, color=TXT2, ha='right', va='bottom')
        months = [datetime.date(2001, m, 1) for m in range(1, 13)]
        ax.set_xticks([2 * np.pi * (m.timetuple().tm_yday - 1) / 366 for m in months]); ax.set_xticklabels([m.strftime('%b') for m in months], color=TXT2, fontsize=9.5)
        ax.grid(color=GRID, lw=0.6); ax.spines['polar'].set_visible(False)
        days, r, ang = s['days'], s['r'], s['ang']
        n = sum(1 for x in days if x <= now)
        for i in range(1, n):
            if (days[i] - days[i - 1]).days > 20: continue
            a0, a1 = ang[i - 1], ang[i]
            if a1 < a0: a1 += 2 * np.pi
            recent = (now - days[i]).days < 45
            ax.plot([a0, a1], [r[i - 1], r[i]], color=ACCENT if recent else ycol(days[i]), lw=2.2 if recent else 1.4, solid_capstyle='round')
        if n:
            ax.scatter([ang[n - 1]], [r[n - 1]], s=40, color=ACCENT, zorder=5, edgecolor=BG, linewidth=1.5)
        ax.text(0, 0, s['lab'], fontsize=22, color=TXT, weight='bold', ha='center', va='center')
        if n: fig.text(0.17 + pi * 0.33, 0.03, f"geomean ×{s['gs'][n - 1]:.2f}", fontsize=14, color=TXT, ha='center')
    fig.text(0.96, 0.93, now.strftime('%d %B %Y'), fontsize=22, color=ACCENT, ha='right')
    fig.savefig(path); plt.close(fig)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    only = os.environ.get('ONLY')
    idx = [int(x) for x in only.split(',')] if only else range(NF)
    with Pool(14) as p:
        p.starmap(draw, [(f, f'{out}/f{f:05d}.png') for f in idx])
    print(NF, 'frames')
