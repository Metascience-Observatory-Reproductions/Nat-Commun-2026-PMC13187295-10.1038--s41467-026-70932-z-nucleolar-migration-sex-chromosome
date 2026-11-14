"""Regenerate three blocks of values in the source-data workbook of the paper with NumPy only.

One seeded stream, np.random.seed(1) (the legacy NumPy generator), 26 standard-normal draws z[0..25]:

  block A   Extended Data Fig.7A-B  "Ser2P / Early PAC / Senp3SKO"  B8:B24   1.2042575 + 0.4555767 * z[0:17]   (6 decimals)
  block B   Extended Data Fig.7A-B  "Ser2P / Mid PAC / WT"          E12:E24  0.16696042509 + 0.10716445986 * z[13:26]  (9 decimals)
  block C   Fig.2D  "NPM1 and gammaH2AX colocalization / Senp3SKO / II-V"  H8:V8   0.29441 + 0.12344 * z[0:15]  (4 decimals)

A published cell counts as reproduced when it equals the generated value rounded to the printed
number of decimals. The published values are read from the transcribed CSV next to this file.
Writes compare.csv (published, generated = exact float, diff = published - generated) and exits
non-zero unless every cell is reproduced.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
z = np.random.RandomState(1).standard_normal(26)

# name: (sheet, group, first cell index in that group, n, a, b, stream offset, printed decimals)
BLOCKS = {
    'A': dict(sheet='Extended Data Fig.7A-B', group='Ser2P / Early PAC / Senp3SKO', first='B8', n=17,
              a=1.2042575, b=0.4555767, offset=0, decimals=6),
    'B': dict(sheet='Extended Data Fig.7A-B', group='Ser2P / Mid PAC / WT', first='E12', n=13,
              a=0.16696042509, b=0.10716445986, offset=13, decimals=9),
    'C': dict(sheet='Fig.2D', group='NPM1 and γH2AX colocalization / Senp3SKO / II-V', first='H8', n=15,
              a=0.29441, b=0.12344, offset=0, decimals=4),
}

pub = {}
csv_path = [p for p in HERE.glob('*.csv') if p.name != 'compare.csv'][0]
for r in csv.DictReader(open(csv_path, encoding='utf-8')):
    pub[(r['sheet'], r['cell'])] = (r['group'], r['published'])

rows, summary, bad = [], [], 0
for name, B in BLOCKS.items():
    col, r0 = B['first'][0], int(B['first'][1:])
    row_wise = B['sheet'] == 'Fig.2D'
    gen = B['a'] + B['b'] * z[B['offset']:B['offset'] + B['n']]
    ok = 0
    for i, g in enumerate(gen):
        cell = (chr(ord(col) + i) + str(r0)) if row_wise else f'{col}{r0 + i}'
        group, text = pub[(B['sheet'], cell)]
        assert group == B['group'], (cell, group)
        p = float(text)
        same = float(f"{g:.{B['decimals']}f}") == p
        ok += same
        d = p - g
        rows.append({'block': name, 'sheet': B['sheet'], 'cell': cell, 'group': group, 'stream_index': B['offset'] + i,
                     'published': text, 'generated': repr(float(g)), 'diff': '0' if d == 0 else f'{d:.2e}'})
    bad += B['n'] - ok
    summary.append((name, ok, B['n']))
    print(f"block {name}: {B['sheet']} [{B['group']}] {B['first']}..: {ok} of {B['n']} cells reproduced "
          f"(a={B['a']}, b={B['b']}, z[{B['offset']}:{B['offset'] + B['n']}], {B['decimals']} decimals)")

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
tot_ok = sum(s[1] for s in summary)
tot = sum(s[2] for s in summary)
print(f'\n{tot_ok} of {tot} cells reproduced at the printed precision.')
sys.exit(0 if bad == 0 else 1)
