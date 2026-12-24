import json, math, re, datetime
D = '/root/viz3571/data'
def vkey(v):
    if v == 'master': return (999, 0, 0, 0)
    p = [int(x) for x in re.findall(r'\d+', v)]
    return tuple(p + [0] * (4 - len(p)))
def nominal_date(v, rd):
    if v == 'master': return datetime.date.fromisoformat(rd)
    k = vkey(v)
    if k[0] in (0, 1): return datetime.date.fromisoformat(rd)
    if k[0] == 18:
        return datetime.date(2018, 7, 20) + datetime.timedelta(days=int((k[1] - 1) / 16 * 160))
    if k[0] == 19:
        return datetime.date(2019, 1, 10) + datetime.timedelta(days=int((k[1] - 1) / 17 * 350))
    return datetime.date(2000 + k[0], min(k[1], 12), 15)
def load_versions():
    d = json.load(open(f'{D}/versions.json'))
    vs = sorted(d['versions'], key=lambda v: vkey(v['version']))
    for v in vs:
        v['ndate'] = nominal_date(v['version'], v['date'])
    return d['datasets'], vs
def ratios(rows, key='hot', lo=0, n=None):
    """rows: list of dicts with key -> list of times; returns per-row lists of ratio vs best row per query (None for missing)."""
    n = n or len(rows[0][key]) - lo
    best = []
    for q in range(lo, lo + n):
        vals = [r[key][q] for r in rows if r[key][q] is not None]
        best.append(min(vals) if vals else None)
    out = []
    for r in rows:
        out.append([((0.01 + r[key][lo + i]) / (0.01 + best[i])) if (r[key][lo + i] is not None and best[i] is not None) else None for i in range(n)])
    return out
def geomean(xs, missing=None):
    v = [x for x in xs if x is not None]
    if not v: return None
    return math.exp(sum(math.log(x) for x in v) / len(v))
