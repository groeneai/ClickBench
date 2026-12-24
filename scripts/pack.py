import sys, json, math, subprocess
sys.path.insert(0, '/root/viz3571/scripts')
from common import *
CB = '/root/viz3571/ClickBench'
def rnd(x):
    if x is None: return None
    if x == 0: return 0
    return float(f'{x:.3g}')
ds, vs = load_versions()
qs = []
for d in ds:
    qs.append([l.rstrip('\n') for l in open(f'{CB}/versions/queries/{d["name"]}.sql') if l.strip()])
V = dict(datasets=[dict(name=d['name'], offset=d['offset'], size=d['size'], queries=q) for d, q in zip(ds, qs)],
         versions=[dict(v=(x['actual'] if x['version'] == 'master' else x['version']), m=x['version'] == 'master', d=x['ndate'].isoformat(),
                        hot=[rnd(t) for t in x['hot']], cold=[rnd(t) for t in x['cold']]) for x in vs])
s = json.dumps(V, separators=(',', ':'), ensure_ascii=False)
open('/root/viz3571/web/versions-data.json', 'w').write(s); print('versions', len(s))
hw = json.load(open(f'{D}/hardware.json'))
node = subprocess.run(['node', '-e', """
const fs=require('fs'); let s=fs.readFileSync('%s/data.generated.js','utf8'); s=s.replace(/^const data =/m,'global.data ='); eval(s);
const x=data.filter(d=>d.machine==='c6a.4xlarge').map(d=>({n:d.system, tags:d.tags, tuned:d.tuned, date:d.date, r:d.result}));
process.stdout.write(JSON.stringify(x));""" % CB], capture_output=True, text=True, check=True).stdout
sysd = json.loads(node)
def hot(q): v = [t for t in q[1:] if t is not None]; return min(v) if v else None
hits_q = [l.rstrip('\n') for l in open(f'{CB}/versions/queries/hits.sql') if l.strip()]
H = dict(queries=hits_q,
         hardware=[dict(n=h['machine'], hot=[rnd(t) for t in h['hot']], cold=[rnd(t) for t in h['cold']]) for h in hw],
         systems=[dict(n=x['n'], tags=x['tags'], hot=[rnd(hot(q)) for q in x['r']], cold=[rnd(q[0]) if q else None for q in x['r']]) for x in sysd if len(x['r']) == 43])
seen = {}
for x in H['systems']:
    c = seen.get(x['n'], 0) + 1; seen[x['n']] = c
    if c > 1: x['n'] += f' #{c}'
s = json.dumps(H, separators=(',', ':'), ensure_ascii=False)
open('/root/viz3571/web/radar-data.json', 'w').write(s); print('radar', len(s), len(H['hardware']), len(H['systems']))
