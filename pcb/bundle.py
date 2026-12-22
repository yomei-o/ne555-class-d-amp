"""Seeed zip + BOM for one board. usage: python bundle.py BOARD"""
import csv, os, sys, zipfile, importlib.util
spec = importlib.util.spec_from_file_location('boards', 'boards.py'); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
name = sys.argv[1]; fab = os.path.join(name, 'fab')
files = [f for f in sorted(os.listdir(fab)) if f.endswith(('.gtl', '.gbl', '.gto', '.gbo', '.gts', '.gbs', '.gm1', '.drl'))]
with zipfile.ZipFile(os.path.join(name, f'{name}_seeed_gerber.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(os.path.join(fab, f), f)
rows = {}
for ref, key, val, *_ in B.BOARDS[name]['parts']:
    if key != 'MH':
        rows.setdefault((val, B.FP[key][1]), []).append(ref)
with open(os.path.join(name, f'{name}_bom.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['記号', '値・型番', '数', 'フットプリント'])
    for (val, fp), refs in sorted(rows.items(), key=lambda kv: kv[1][0]):
        w.writerow([', '.join(refs), val, len(refs), fp])
print('zip:', len(files), 'files; bom:', len(rows), 'lines')
