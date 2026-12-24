import sys, math, numpy as np
sys.path.insert(0, '/root/viz3571/scripts')
from common import *
from style import *
from matplotlib.colors import ListedColormap
ds, vs = load_versions()
R = ratios(vs, lo=0, n=349)
M = np.array([[np.nan if x is None else min(1, math.log10(x) / 3) for x in r] for r in R]).T  # queries x versions; 0 = fastest
cm = SEQ.reversed().copy(); cm.set_bad(BG)
fig = plt.figure(figsize=(20, 12), dpi=120)
ax = fig.add_axes([0.1, 0.08, 0.83, 0.8])
ax.imshow(M, aspect='auto', cmap=cm, vmin=0, vmax=1, interpolation='nearest')
for d in ds:
    ax.axhline(d['offset'] - 0.5, color=BG, lw=2)
    ax.text(-2, d['offset'] + d['size'] / 2, f"{d['name']} ({d['size']})", ha='right', va='center', fontsize=11, color=TXT)
ax.set_yticks([])
yrs = [v['ndate'].year for v in vs]
ticks = []
for i in range(len(vs)):
    if (i == 0 or yrs[i] != yrs[i - 1]) and (not ticks or i - ticks[-1] >= 5): ticks.append(i)
ax.set_xticks(ticks); ax.set_xticklabels([str(yrs[i]) for i in ticks], fontsize=10)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
fig.text(0.1, 0.94, 'Every query of the versions benchmark on every ClickHouse release', fontsize=24, color=TXT, weight='bold')
fig.text(0.1, 0.905, '349 queries of 11 datasets (rows) on 207 releases (columns, oldest left; one column per release, so busy years are wider). Hot runs, c7a.4xlarge.', fontsize=12.5, color=TXT2)
fig.text(0.1, 0.885, 'Color: time relative to the fastest release of that query, log scale. Empty: the query did not run on that release (a missing feature, an error or a timeout).', fontsize=12.5, color=TXT2)
cax = fig.add_axes([0.945, 0.3, 0.012, 0.4])
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cm, norm=plt.Normalize(0, 1)), cax=cax)
cb.set_ticks([0, 1/3, 2/3, 1]); cb.set_ticklabels(['×1', '×10', '×100', '≥×1000']); cb.outline.set_visible(False)
cax.tick_params(colors=TXT2, length=0)
fig.savefig('/root/viz3571/out/clickhouse-history-fabric.png')
print('ok')
