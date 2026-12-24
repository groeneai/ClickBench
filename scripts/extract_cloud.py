import json, glob, collections
fs = [f for f in glob.glob('/root/viz3571/ClickBench/clickhouse-cloud/results/**/*.json', recursive=True)]
print(len(fs))
rows = collections.defaultdict(list)
for f in fs:
    m = json.load(open(f))
    if 'result' not in m or len(m['result']) != 43: continue
    rows[(m['system'], m['machine'])].append((m['date'], [min([t for t in q[1:] if t is not None], default=None) if q else None for q in m['result']], f))
for k, v in sorted(rows.items(), key=lambda kv: -len(kv[1]))[:12]:
    print(len(v), k, min(x[0] for x in v), max(x[0] for x in v))
json.dump({f'{k[0]}|{k[1]}': sorted([(d, h) for d, h, _ in v], key=lambda x: x[0]) for k, v in rows.items()}, open('/root/viz3571/data/cloud.json', 'w'))
