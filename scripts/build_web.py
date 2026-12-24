import sys
for src, data, out in [('history3d.src.html', 'versions-data.json', 'history3d.html'), ('radar.src.html', 'radar-data.json', 'radar.html')]:
    try: s = open(f'/root/viz3571/web/{src}').read()
    except FileNotFoundError: continue
    d = open(f'/root/viz3571/web/{data}').read().replace('</', '<\\/')
    open(f'/root/viz3571/web/{out}', 'w').write(s.replace('/*DATA*/null', d))
    print(out, len(s) + len(d))
