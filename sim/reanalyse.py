"""Re-run analyse() on existing .dat files (adds ripple_vrms). usage: python reanalyse.py OUTDIR in.json out.json"""
import json
import os
import sys
import numpy as np
import run_sim

out, src, dst = sys.argv[1:4]
res = json.load(open(src))
for r in res:
    dat = os.path.join(out, r['name'] + '.dat')
    if not os.path.exists(dat):
        print('missing', r['name']); continue
    d = np.loadtxt(dat)
    kind = 'article' if r['kind'] == 'art' else r['kind']
    rl = 22 if r['kind'] == 'art' else 8
    n = run_sim.analyse(d, r['freq'], rl, kind=kind)
    r.update(n)
    print(r['name'], round(r['p_w'], 4), round(r['thd_pct'], 3), 'ripple', round(r['ripple_vrms'], 4))
json.dump(res, open(dst, 'w'), indent=1)
