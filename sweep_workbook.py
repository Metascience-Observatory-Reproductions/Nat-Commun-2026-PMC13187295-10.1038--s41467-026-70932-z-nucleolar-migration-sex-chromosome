"""Sweep every numeric run of the source-data workbook against NumPy seed 0-10 streams (optional, ~5 min).

Needs sources/41467_2026_70932_MOESM8_ESM.xlsx (the paper's source-data workbook, not committed) and openpyxl.
Every contiguous run of >= 8 numbers in a row or a column (all sub-windows for runs up to 40 values; the 40 shortest
prefixes/suffixes of the first 300 values of longer runs) is compared with every window of the first 600 draws of
np.random.RandomState(seed).standard_normal and .random_sample, seeds 0-10. A window "matches" when an affine fit
a + b * draw leaves every residual within 1.5 half-units of the run's printed precision; windows printed so coarsely that
1.5 half-units exceed 1% of their SD are skipped and counted.
Output: screen/workbook_sweep.txt (one line per matching window, then a count of what was tested).

Run:  python sweep_workbook.py
"""
import sys
from pathlib import Path

import numpy as np
import openpyxl
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
XLSX = HERE / 'sources' / '41467_2026_70932_MOESM8_ESM.xlsx'
OUT = HERE / 'screen' / 'workbook_sweep.txt'
MIN_RUN, N_DRAWS = 8, 600
WINDOWS = {}
for seed in range(11):
    WINDOWS[(seed, 'normal')] = np.random.RandomState(seed).standard_normal(N_DRAWS)
    WINDOWS[(seed, 'uniform')] = np.random.RandomState(seed).random_sample(N_DRAWS)


def decimals(v):
    s = repr(float(v))
    return 0 if 'e' in s or '.' not in s else len(s.split('.')[1].rstrip('0')) if s.split('.')[1] != '0' else 0


def runs(vals):
    out, cur = [], []
    for i, v in enumerate(vals):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            cur.append((i, float(v)))
        else:
            if len(cur) >= MIN_RUN:
                out.append(cur)
            cur = []
    if len(cur) >= MIN_RUN:
        out.append(cur)
    return out


def subwindows(run):
    if len(run) <= 40:
        return [run[a:b] for a in range(len(run)) for b in range(a + MIN_RUN, len(run) + 1)]
    r = run[:300]
    return [r[a:] for a in range(0, min(len(r) - MIN_RUN, 40))] + [r[:b] for b in range(len(r), max(len(r) - 40, MIN_RUN), -1)]


tested = 0
coarse = 0
lines = []


def test(label, run):
    global tested, coarse
    y = np.array([v for _, v in run])
    if y.std() == 0:
        return
    tol = 1.5 * 0.5 * 10.0 ** -min(max(decimals(v) for _, v in run), 12)
    if tol > 0.01 * y.std():      # too coarse to tell a generator from chance: not tested
        coarse += 1
        return
    tested += 1
    n = len(y)
    yc = y - y.mean()
    for key, s in WINDOWS.items():
        W = sliding_window_view(s, n)
        Wc = W - W.mean(1, keepdims=True)
        b = (Wc @ yc) / (Wc * Wc).sum(1)
        resid = np.abs(yc[None, :] - b[:, None] * Wc).max(1)
        j = int(np.argmin(resid))
        if resid[j] <= tol:
            lines.append(f'MATCH {label} [{run[0][0] + 1}..{run[-1][0] + 1}] n={n} seed={key[0]} {key[1]} stream_offset={j} max_resid={resid[j]:.2e} tol={tol:.2e}')


wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
for ws in wb.worksheets:
    rows = list(ws.iter_rows(max_row=2000, values_only=True))
    if not rows:
        continue
    width = max(len(r) for r in rows)
    for ci in range(width):
        col = [r[ci] if ci < len(r) else None for r in rows]
        for run in runs(col):
            for sub in subwindows(run):
                test(f'{ws.title} column {ci + 1} rows', sub)
    for ri, r in enumerate(rows):
        for run in runs(list(r)):
            for sub in subwindows(run):
                test(f'{ws.title} row {ri + 1} columns', sub)
OUT.parent.mkdir(exist_ok=True)
lines.append(f'SKIPPED {coarse} windows whose printed precision is coarser than 1% of their SD (a match would not be informative)')
lines.append(f'TESTED {tested} windows from {len(wb.worksheets)} sheets against {len(WINDOWS)} streams (seeds 0-10, normal and uniform), first {N_DRAWS} draws each')
OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines[-2:]), f'; {len(lines) - 2} matching windows, see {OUT.relative_to(HERE)}')
