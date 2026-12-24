import json, glob, os, collections, math
CB = '/root/viz3571/ClickBench'
OUT = '/root/viz3571/data'
ORDER = "mgbench ssb hits uk ontime taxi coffeeshop tpch tpcds job jsonbench".split()
sizes = {ds: sum(1 for l in open(f'{CB}/versions/queries/{ds}.sql') if l.strip()) for ds in ORDER}
off = {}; o = 0
for ds in ORDER: off[ds] = o; o += sizes[ds]
def hot(tr):
    v = [t for t in tr[1:] if t is not None]
    return min(v) if v else None
vers = []
for f in glob.glob(f'{CB}/versions/results/*.json'):
    d = json.load(open(f))
    r = d['result']
    vers.append(dict(version=d['version'], actual=d.get('actual_version'), date=d['release_date'],
                     hot=[hot(t) if t else None for t in r], cold=[(t[0] if t else None) for t in r]))
vers.sort(key=lambda v: (v['date'], v['version']))
json.dump(dict(datasets=[dict(name=ds, offset=off[ds], size=sizes[ds]) for ds in ORDER], versions=vers), open(f'{OUT}/versions.json', 'w'))
h0 = off['hits']
for v in vers[::15] + vers[-3:]:
    hh = v['hot'][h0:h0+43]
    print(v['date'], v['version'], 'hits ok', sum(x is not None for x in hh), 'all ok', sum(x is not None for x in v['hot']))
# hardware
hw = []
for f in glob.glob(f'{CB}/hardware/results/*.json'):
    d = json.load(open(f))
    r = d['result']
    if len(r) != 43: continue
    hw.append(dict(machine=d['machine'], time=d.get('time'), tags=d.get('tags', []),
                   hot=[min([t for t in q[1:] if t is not None], default=None) for q in r],
                   cold=[q[0] for q in r]))
json.dump(hw, open(f'{OUT}/hardware.json', 'w'))
print('hardware', len(hw))
