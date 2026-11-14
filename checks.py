"""Consistency checks on the published values that need no generator draws beyond seed 1's first 26.

1. The transcribed CSV equals the source-data workbook (when sources/ holds it).
2. Blocks A (Extended Data Fig.7A-B B8:B22) and C (Fig.2D H8:V8) are the same draws on two different scales.
3. Stream positions 13-16 appear in blocks A and B.
4. How well the affine parameters (a, b) are pinned down by each block.
5. The cells next to each block (E4:E11, B4:B7, Fig.2D B8:G8) are not on the stream.
6. Printed precision down each column of the Extended Data Fig.7A-B sheet.
7. Repeated values and offset copies in the Extended Data Fig.7A-B sheet.
8. Fig.2D, WT row II-V: spacing of the values.
9. Recomputed group means, SEM and t-tests for the matched columns / rows.

Run:  python checks.py
"""
import csv
import itertools
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
CSV = [p for p in HERE.glob('*.csv') if p.name != 'compare.csv'][0]
z = np.random.RandomState(1).standard_normal(600)

data = defaultdict(dict)       # (sheet, group) -> {cell: text}
order = defaultdict(list)
for r in csv.DictReader(open(CSV, encoding='utf-8')):
    data[(r['sheet'], r['group'])][r['cell']] = r['published']
    order[(r['sheet'], r['group'])].append(r['cell'])


def col(sheet, group, cells=None):
    d = data[(sheet, group)]
    cells = cells or order[(sheet, group)]
    return np.array([float(d[c]) for c in cells])


def rng_cells(prefix, a, b):
    return [f'{prefix}{i}' for i in range(a, b + 1)]


E7 = 'Extended Data Fig.7A-B'
G_A = 'Ser2P / Early PAC / Senp3SKO'
G_B = 'Ser2P / Mid PAC / WT'
G_C = 'NPM1 and γH2AX colocalization / Senp3SKO / II-V'
A = col(E7, G_A, rng_cells('B', 8, 24))
B = col(E7, G_B, rng_cells('E', 12, 24))
C = col(('Fig.2D'), G_C, [f'{c}8' for c in 'HIJKLMNOPQRSTUV'])
PA, PB, PC = (1.2042575, 0.4555767), (0.16696042509, 0.10716445986), (0.29441, 0.12344)

print('1. Transcription vs the source-data workbook')
xlsx = HERE / 'sources' / '41467_2026_70932_MOESM8_ESM.xlsx'
try:
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    bad = n = 0
    for (sheet, group), cells in data.items():
        ws = wb[sheet]
        for cell, text in cells.items():
            n += 1
            bad += float(ws[cell].value) != float(text)
    print(f'   {n - bad} of {n} transcribed cells equal the workbook cell')
except (ImportError, FileNotFoundError):
    print('   skipped (needs openpyxl and sources/41467_2026_70932_MOESM8_ESM.xlsx)')

print('\n2. Block A and block C are the same 15 draws on two scales (Pearson r of the printed values)')
r = np.corrcoef(A[:15], C)[0, 1]
za, zc = (A[:15] - PA[0]) / PA[1], (C - PC[0]) / PC[1]
print(f'   r(B8:B22, H8:V8) = {r:.9f}   (n = 15; largest |difference| of the two standardised series = {np.abs(za - zc).max():.1e},'
      f' within the rounding of the 4-decimal values, {0.5e-4 / PC[1]:.1e})')

print('\n3. Stream positions 13-16 appear in block A (B21:B24) and block B (E12:E15)')
za2, zb2 = (A[13:17] - PA[0]) / PA[1], (B[:4] - PB[0]) / PB[1]
print(f'   r = {np.corrcoef(A[13:17], B[:4])[0, 1]:.9f} (n = 4); standardised values A {np.round(za2, 4).tolist()}  B {np.round(zb2, 4).tolist()}')

print('\n4. How well each block pins down (a, b): range of value = a + b * draw that keeps every printed value')


def feasible(y, zz, tol):
    n = len(y)
    A_ub = np.vstack([np.c_[np.ones(n), zz], -np.c_[np.ones(n), zz]])
    b_ub = np.r_[y + tol, -(y - tol)]
    out = []
    for obj in ([1, 0], [-1, 0], [0, 1], [0, -1]):
        res = linprog(obj, A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * 2, method='highs')
        out.append(res.x)
    return out[0][0], out[1][0], out[2][1], out[3][1]


for name, y, off, tol, par in (('A', A, 0, 0.5e-6, PA), ('B', B, 13, 0.5e-9, PB), ('C', C, 0, 0.5e-4, PC)):
    lo_a, hi_a, lo_b, hi_b = feasible(y, z[off:off + len(y)], tol)
    print(f'   block {name} ({len(y)} values): a in [{lo_a:.10f}, {hi_a:.10f}], b in [{lo_b:.10f}, {hi_b:.10f}]; used a={par[0]}, b={par[1]}')
# smallest number of decimals at which round parameters reproduce block B
zB = z[13:26]
for d in range(4, 11):
    a0, b0 = 0.16696042509, 0.10716445986
    grid_a = np.round(np.arange(a0 - 3e-8, a0 + 3e-8, 10.0 ** -d), d)
    grid_b = np.round(np.arange(b0 - 3e-8, b0 + 3e-8, 10.0 ** -d), d)
    hit = [(x, w) for x in grid_a for w in grid_b if np.abs(x + w * zB - B).max() <= 0.5e-9]
    if hit:
        print(f'   block B: shortest parameters that reproduce all 13 values at 9 decimals have {d} decimals, e.g. a={hit[0][0]}, b={hit[0][1]}')
        break
else:
    print('   block B: no (a, b) with <= 10 decimals reproduces all 13 values at 9 decimals (searched +-3e-8 around the fit)')

print('\n5. Neighbouring cells that are NOT on the stream')
yE = col(E7, G_B, rng_cells('E', 4, 11))
best = max((abs(np.corrcoef(yE, z[k:k + 8])[0, 1]), k) for k in range(0, 590))
print(f'   E4:E11 (8 values above block B): best |r| with any 8 consecutive seed-1 draws = {best[0]:.3f} at offset {best[1]}'
      f'; with block B\'s (a, b) the draws they would need are {np.round((yE - PB[0]) / PB[1], 3).tolist()}, stream positions 5-12 are {np.round(z[5:13], 3).tolist()}')
yB = col(E7, G_A, rng_cells('B', 4, 7))
print(f'   B4:B7 (4 values above block A): {yB.tolist()}; block A\'s scale would need stream positions -4..-1')
yC = col('Fig.2D', G_C, [f'{c}8' for c in 'BCDEFG'])
print(f'   Fig.2D B8:G8 (6 values left of block C): {yC.tolist()} (printed to 2 decimals); positions after 14 are not used: block C stops at V8 (position 14)')

print('\n6. Printed precision (decimals) down each column of the Extended Data Fig.7A-B sheet, rows 4-24')
for g in [k[1] for k in data if k[0] == E7]:
    cells = order[(E7, g)]
    dec = [len(data[(E7, g)][c].split('.')[1]) if '.' in data[(E7, g)][c] else 0 for c in cells]
    runs_ = [(k, len(list(v))) for k, v in itertools.groupby(dec)]
    print(f'   {g:<28} ' + ', '.join(f'{k}d x{n}' for k, n in runs_))

print('\n7. Repeated values and offset copies in the Extended Data Fig.7A-B sheet')
cells_all = {(c, g): float(t) for (s, g), d in data.items() if s == E7 for c, t in d.items()}
seen = defaultdict(list)
for (c, g), v in cells_all.items():
    seen[v].append(f'{c} [{g}]')
for v, where in seen.items():
    if len(where) > 1:
        print(f'   {v!r} appears {len(where)} times: {"; ".join(where)}')
for g in sorted({g for (_, g) in cells_all}):
    items = [(c, v) for (c, gg), v in cells_all.items() if gg == g]
    for (c1, v1), (c2, v2) in itertools.combinations(items, 2):
        d = abs(v1 - v2)
        if d > 0 and abs(d * 10 - round(d * 10)) < 1e-6 and len(repr(v1)) >= 9:
            print(f'   {c1}={v1} and {c2}={v2} in [{g}] differ by exactly {d:.1f}')
tail = [(c, t) for (s, g), d in data.items() if s == E7 and g == 'Ser5P / Early PAC / Npm1SKO' for c, t in d.items()]
n585 = sum(t.endswith('585') for _, t in tail)
print(f'   Ser5P / Early PAC / Npm1SKO: {n585} of {len(tail)} values end in the digits ...585 ({", ".join(c for c, t in tail if t.endswith("585"))})')

print('\n8. Fig.2D, WT row II-V (NPM1 and gammaH2AX), H4:V4')
w = col('Fig.2D', 'NPM1 and γH2AX colocalization / WT / II-V', [f'{c}4' for c in 'HIJKLMNOPQRSTUV'])
steps = np.diff(w)
print('   values:', w.tolist())
print('   successive differences:', np.round(steps, 4).tolist())
print(f'   differences in units of 0.008: {np.round(steps / 0.008, 2).tolist()}')
near = int((np.abs(steps / 0.008 - np.round(steps / 0.008)) < 0.02).sum())
print(f'   {near} of {len(steps)} successive differences are within 0.00016 of a whole multiple of 0.008; H4:U4 rises from {w[0]} to {w[-2]}, V4 = {w[-1]} is outside that run')
print(f'   cells in the row: {len(order[("Fig.2D", "NPM1 and γH2AX colocalization / WT / II-V")])} (the legend says "n = 21 per group")')

print('\n9. Recomputed summaries (mean, SEM, n); the legends report "mean +/- s.e.m." and a two-tailed unpaired t-test but give no numbers in the text')
def summ(sheet, g):
    v = col(sheet, g)
    return v, f'n={len(v)} mean={v.mean():.4f} SEM={v.std(ddof=1) / np.sqrt(len(v)):.4f}'
for sheet, g1, g2 in ((E7, 'Ser2P / Early PAC / WT', 'Ser2P / Early PAC / Senp3SKO'),
                      (E7, 'Ser2P / Mid PAC / WT', 'Ser2P / Mid PAC / Senp3SKO'),
                      ('Fig.2D', 'NPM1 and γH2AX colocalization / WT / II-V', 'NPM1 and γH2AX colocalization / Senp3SKO / II-V'),
                      ('Fig.2D', 'NPM1 and γH2AX colocalization / WT / I', 'NPM1 and γH2AX colocalization / Senp3SKO / I')):
    v1, s1 = summ(sheet, g1)
    v2, s2 = summ(sheet, g2)
    t = stats.ttest_ind(v1, v2)
    print(f'   {sheet}: {g1} ({s1}) vs {g2} ({s2}): Student t = {t.statistic:.3f}, p = {t.pvalue:.2e}')
