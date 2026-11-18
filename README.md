# Reproducing data in "Nucleolar migration regulates meiotic sex chromosome inactivation via phase separation during mammalian spermatogenesis" with a random number generator

**Summary**

- 45 cells of the paper's Source data workbook equal the output of one seeded NumPy stream (`np.random.seed(1)`, normal draws): 17 cells in "Extended Data Fig.7A-B" (B8:B24, Ser2P / Early PAC / Senp3SKO), 13 cells in the same sheet (E12:E24, Ser2P / Mid PAC / WT) and 15 cells in "Fig.2D" (H8:V8, NPM1 and γH2AX colocalization / Senp3SKO / II-V).
- Each block is `a + b * z`, with `z` the seed-1 draws at stream positions 0-16, 13-25 and 0-14 and a different `a`, `b` per block. All 45 cells equal the generated value rounded to the printed number of decimals (6, 9 and 4).
- The paper describes the Fig. 2D cells as "Pearson’s R values of co-localization between γH2AX and NPM1 or SENP3 in PAC (n = 21 per group)" from tissue sections of knockout mice, and gives no sign that any value was generated.
- The Fig. 2D block and the Extended Data Fig.7A-B Senp3SKO block are the same 15 draws on two scales (Pearson r = 0.999999989 between the printed values), although the two panels show different measurements.

## Paper

Mengjing Li, Zhenhai Du, Hanzhen Li, Mingyu Zhang, Yining Liu, Fengyu Zhang, Liangjun Hu, Lichuan Gu, Xiangfeng Chen, Tao Huang, Gang Lu, Wai-Yee Chan, Fei Gao, Zi-Jiang Chen, Wei Xie, Hongbin Liu. "Nucleolar migration regulates meiotic sex chromosome inactivation via phase separation during mammalian spermatogenesis". *Nature Communications* 17, 4485 (2026). DOI: [10.1038/s41467-026-70932-z](https://doi.org/10.1038/s41467-026-70932-z). Europe PMC: [PMC13187295](https://europepmc.org/article/PMC/PMC13187295).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table or Dataset

The values are in the paper's Source data workbook (`41467_2026_70932_MOESM8_ESM.xlsx`, listed as "Source data" in the article). The Data availability statement says: "The raw data of quantifications presented in the main figures and Supplementary Figs. are provided as Source data with this paper."

- **Fig.2D** (main Fig. 2D legend): "Pearson’s R values of co-localization between γH2AX and NPM1 or SENP3 in PAC (n = 21 per group) analyzed by colocalization finder (http://punias.free.fr/ImageJ/colocalization-finder.html) shown as the mean ± s.e.m. for three independent experiments. Two-tailed unpaired t-test." The sheet has 21 cells per row; the matched row is "Senp3SKO", "II-V" under "NPM1 and γH2AX colocalization".
- **Extended Data Fig.7A-B** (cited in the Results as "Supplementary Fig. 7A, B"): "In WT PACs, both Ser2P and Ser5P signals were distributed throughout the nucleus except the transcriptionally silenced XY chromosomes (Supplementary Fig. 7A, B). In contrast, Npm1SKO and Senp3SKO PACs exhibited strong Ser2P and Ser5P accumulation within the XY body, comparable to the levels on autosomes". The legend of that supplementary figure is not in the article XML, so what the numbers measure is read from the sheet's labels (Ser2P / Ser5P, Early / Mid PAC, WT / Senp3SKO / Npm1SKO).

The paper does not mention simulation or generated values for these quantifications; its only "random" sentences describe biology and Hi-C read sampling.

## Finding

The recipe, in the language of the replay (the paper names no programming language for these values):

```python
import numpy as np
np.random.seed(1)
z = np.random.standard_normal(26)          # z[0] = 1.6243453636632417
A = 1.2042575      + 0.4555767      * z[0:17]    # Extended Data Fig.7A-B  B8:B24,  6 decimals
B = 0.16696042509  + 0.10716445986  * z[13:26]   # Extended Data Fig.7A-B  E12:E24, 9 decimals
C = 0.29441        + 0.12344        * z[0:15]    # Fig.2D  H8:V8,                   4 decimals
```

- **Ranges.** A runs from 0.15573 to 1.999153, B from 0.049013165 to 0.289634123, C from 0.0103 to 0.5098; all are scaled normal draws.
- **Stream positions.** A and C both start at position 0 of the seed-1 stream; B starts at position 13, so positions 13-16 are used in both A (B21:B24) and B (E12:E15). Each block therefore restarts the stream, as if `np.random.seed(1)` were called again.
- **Parameters.** `a` and `b` are fitted: each block's range of acceptable `(a, b)` is printed by `checks.py` (check 4). For A and C they are round at 7 and 5 decimals; for B, no `(a, b)` with 10 or fewer decimals reproduces all 13 cells at 9 decimals.
- **Kit note.** The generated kit in `rngdetect_replay_kit/` fits block B's `a`, `b` through two endpoint cells, so it reproduces only 3 of its 11 claimed B cells at 9 decimals. `replay.py` here uses the minimax fit (`a`, `b` as in the recipe) and reproduces all 13 cells E12:E24 (the kit does not claim E19 and E20).
- **Precision.** A is printed to 6 decimals inside a column otherwise printed to 9 (check 6); B is printed to 9, like its column; C to 4, next to six 2-decimal cells.

Replay: `python replay.py` prints, for each block, `17 of 17`, `13 of 13`, `15 of 15` and ends with

`45 of 45 cells reproduced at the printed precision.`

It writes `compare.csv` (published, exact generated float, difference) and exits non-zero if any cell fails. The transcribed CSV holds 545 cells of the three sheets with their cell addresses.

## Published vs generated values

First and last rows of each block; all 45 rows are in `compare.csv`.

<table>
<tr><th>block</th><th>cell</th><th>stream position</th><th>published</th><th>generated (rounded as printed)</th></tr>
<tr><td colspan="5"><b>A</b>: Extended Data Fig.7A-B, Ser2P / Early PAC / Senp3SKO (stream positions 0-16)</td></tr>
<tr><td>A</td><td>B8</td><td>0</td><td>1.944271</td><td>1.944271</td></tr>
<tr><td>A</td><td>B9</td><td>1</td><td>0.925556</td><td>0.925556</td></tr>
<tr><td>A</td><td>B10</td><td>2</td><td>0.963635</td><td>0.963635</td></tr>
<tr><td colspan="5">… (12 more rows in compare.csv)</td></tr>
<tr><td>A</td><td>B23</td><td>15</td><td>0.703173</td><td>0.703173</td></tr>
<tr><td>A</td><td>B24</td><td>16</td><td>1.125703</td><td>1.125703</td></tr>
<tr><td colspan="5"><b>B</b>: Extended Data Fig.7A-B, Ser2P / Mid PAC / WT (stream positions 13-25)</td></tr>
<tr><td>B</td><td>E12</td><td>13</td><td>0.125803448</td><td>0.125803448</td></tr>
<tr><td>B</td><td>E13</td><td>14</td><td>0.288460215</td><td>0.288460215</td></tr>
<tr><td>B</td><td>E14</td><td>15</td><td>0.049091172</td><td>0.049091172</td></tr>
<tr><td colspan="5">… (8 more rows in compare.csv)</td></tr>
<tr><td>B</td><td>E23</td><td>24</td><td>0.263500166</td><td>0.263500166</td></tr>
<tr><td>B</td><td>E24</td><td>25</td><td>0.093689098</td><td>0.093689098</td></tr>
<tr><td colspan="5"><b>C</b>: Fig.2D, NPM1 and γH2AX colocalization / Senp3SKO / II-V (stream positions 0-14)</td></tr>
<tr><td>C</td><td>H8</td><td>0</td><td>0.4949</td><td>0.4949</td></tr>
<tr><td>C</td><td>I8</td><td>1</td><td>0.2189</td><td>0.2189</td></tr>
<tr><td>C</td><td>J8</td><td>2</td><td>0.2292</td><td>0.2292</td></tr>
<tr><td colspan="5">… (10 more rows in compare.csv)</td></tr>
<tr><td>C</td><td>U8</td><td>13</td><td>0.247</td><td>0.2470</td></tr>
<tr><td>C</td><td>V8</td><td>14</td><td>0.4344</td><td>0.4344</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Transcription.** All 545 cells of `<name>.csv` equal the workbook cells (needs `sources/`; skipped otherwise).
2. **Two panels, one set of draws.** Pearson r between Extended Data Fig.7A-B B8:B22 and Fig.2D H8:V8 is 0.999999989 (n = 15). Once each block's `a`, `b` is removed, the two series differ by at most 3.8e-04 draw units, within the rounding of the four-decimal Fig.2D values (4.1e-04). The two panels show different quantities.
3. **Shared positions.** B21:B24 (block A) and E12:E15 (block B) are the same four draws on two scales (r = 1.000000000).
4. **Parameters.** B's `a` lies in [0.1669604247, 0.1669604282] and `b` in [0.1071644590, 0.1071644657]; the other blocks' ranges are also printed.
5. **Neighbouring cells are not on the stream.** E4:E11 (8 cells, best |r| with any 8 consecutive seed-1 draws 0.873), B4:B7 and Fig.2D B8:G8 do not continue the blocks. The workbook-wide sweep (`sweep_workbook.py`, output in `screen/workbook_sweep.txt`) tested 47,039 windows from 60 sheets against NumPy seeds 0-10 (normal and uniform) and found only windows inside the three blocks.
6. **Printed precision.** Column B (Ser2P / Early PAC / Senp3SKO): 9 decimals for B4:B6, 12 for B7 (1.235556667743), 6 for most of B8:B24. Most other columns of that sheet are printed to 8-9 decimals throughout; Ser5P / Early PAC / WT switches to 6 decimals from row 10.
7. **Repeated and offset values** in the same sheet: 1.931021244 in B6 and F6; 0.28542302 in N6 and N8; 0.394719391 in N7 and N10; P8 and P11 differ by exactly 1.0, P9 and P10 by exactly 0.3; 15 of the 21 values in L (Ser5P / Early PAC / Npm1SKO) end in the digits ...585.
8. **Fig.2D, WT II-V.** H4:U4 rise from 0.6758 to 0.8756; 13 of 14 successive differences lie within 0.00016 of a whole multiple of 0.008 (V4 = 0.6678 breaks the run). No generator reproduces this row.
9. **Recomputed summaries.** The text and legends give "mean ± s.e.m." and a "Two-tailed unpaired t-test" but no numbers to compare; `checks.py` prints means, SEMs and t-tests, including the generated cells (Fig.2D II-V, WT vs Senp3SKO: 0.7713 ± 0.0153 vs 0.2850 ± 0.0335, p = 3.6e-16).

## Not explained

- The cells beside each block are not reproduced: B4:B7 and E4:E11 in "Extended Data Fig.7A-B", B8:G8 in "Fig.2D" (checks 5 and the sweep). So only part of each column (17 of 21, 13 of 21, 15 of 21 cells) is on the stream.
- All other columns of "Extended Data Fig.7A-B" (10 more groups), the other seven rows of "Fig.2D" and all of "Fig.2E" (126 cells) are not reproduced by seed 0-10 NumPy normal or uniform streams (`screen/workbook_sweep.txt`). Windows printed to fewer decimals than 1% of their SD (11,776 windows) were too coarse for that sweep to test; the original screen's inputs and findings are in `screen/`.
- Where `a`, `b` come from is unknown; block B's are not round numbers. Why the same draws appear under two different measurements, and why the printed precision changes where it does, is not explained.
- The legend of Supplementary Fig. 7 was not available, so the Ser2P / Ser5P sheet's quantity is inferred from its labels.

## Open checks

- Compare with the Supplementary Information (Supplementary Fig. 7 legend and any source-data description of what each cell is).
- No earlier version (thesis, preprint) was found: a Europe PMC search on the title and on SENP3 AND NPM1 AND spermatocyte returned only this paper.
- Compare the plotted points of Fig. 2D and Supplementary Fig. 7 with the sheet; the figures were not digitised here.
- Only seeds 0-10 of NumPy's legacy generator were swept outside the three blocks; other generators and seeds were covered only by the original screen.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_70932_MOESM8_ESM.xlsx [Extended Data Fig.7A-B], column 'Senp3SKO' | `np.random.seed(1)`, then `np.random.normal(1.2042575, 0.4555767, 17)` | — | 0–16 | 17 of 17 |
| F1B2 | 41467_2026_70932_MOESM8_ESM.xlsx [Extended Data Fig.7A-B], column 'Mid PAC' | `np.random.seed(1)`, then `np.random.normal(0.1669604264428576, 0.10716446238030984, 26)` | — | 13–25 | 3 of 11 |
| F2B1 | 41467_2026_70932_MOESM8_ESM.xlsx [Fig.2D], row 'II-V' | `np.random.seed(1)`, then `np.random.normal(0.29441, 0.12344, 15)` | — | 0–14 | 15 of 15 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Nat-Commun-2026-PMC13187295-10.1038--s41467-026-70932-z-nucleolar-migration-sex-chromosome.csv` | the published values of Extended Data Fig.7A-B, Fig.2D and Fig.2E, transcribed from the Source data workbook (cell address, group label, value) |
| `replay.py` | regenerates the 45 cells with NumPy and compares them; writes `compare.csv` |
| `compare.csv` | published, exact generated float and difference for each reproduced cell |
| `checks.py` | the supporting observations above |
| `sweep_workbook.py` | optional sweep of every run of the workbook against NumPy seeds 0-10 (needs `openpyxl` and `sources/`) |
| `screen/` | `workbook_sweep.txt` (sweep output), `findings.v2.json` and `run_meta.json` (the original screen's findings and inputs) |
| `requirements.txt` | `numpy`, `scipy` (and `openpyxl` for the optional sweep and transcription check) |
| `sources/` | the downloaded workbook; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python sweep_workbook.py   # optional, about 5 minutes, needs sources/
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by the National Natural Science Foundation of China (82571853 to H.B.L, 31988101 to Z.-J.C., 31988101, 31725018 to W.X., 32541006 to Z.D.); the Research Unit of Gametogenesis and Health of ART-Offspring, Chinese Academy of Medical Sciences (2021-I2M-5-001 to Z.-J.C.); the National Key R&D Program of China (2021YFA1100102 to W.X.); the Postdoctoral Innovative Talent Support Program of Shandong province (21520075311028 to M.L.); the China Postdoctoral Science Foundation (2025M782093 to M.L.); the China Postdoctoral Science Fund-Special Fund (2023T160352 to Z.D.), and Tsinghua-Peking Center for Life Sciences (WX). W.X. is a recipient of an HHMI International Research Scholar award and the New Cornerstone Investigator award."
