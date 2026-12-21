# Reproducing data in "Glucose-induced histone lactylation confers metformin resistance in colorectal cancer stem cells" with a random number generator

**Summary**

- All 234 values in sheets A and B of the Source Data file `Supplementary Figure 4.xlsx` (relative Ki67 mean fluorescence intensity in CD133⁺ cells of patient-derived organoids, four groups per sheet) equal the output of NumPy's random-number generator, to all six printed decimals.
- The recipe is one short program per sheet. It seeds NumPy (2025 for sheet A, 888 for sheet B), draws the four groups in column order with `np.random.normal` (mean 1 and SD 0.2 for three groups; 0.6 and 0.15, or 0.45 and 0.1, for the LG+Met group), divides every value by the mean of the LG+PBS group, and rounds to six decimals.
- The paper presents the file as "Source Data" for Supplementary Figure 4, whose legend describes the values as "quantified from individual organoids in different Matrigel domes". No sentence in the article or the Supplementary Information says the values were simulated.
- The published Supplementary Figure 4A and 4B do not plot these values. Their dots have other group sizes (111 and 118 dots for 119 and 115 values), and only 20 values per panel have a dot within the reading tolerance, which is chance level. Sheet C (cell diameter), which no generator reproduces, matches every one of the 155 dots in panel 4C.

## Paper

Xiang-Rui Li, Li Deng, Tian-Ge Zhang, Xin-De Chen, Yun-Han Hu, He-Yang Zhang, Shi-Qi Lin, Zhao-Ting Bu, Hong Zhao, Xiao-Yue Liu, Yue Chen, Zhi-Jian Zhang, Xiang Tao, Min Tang, Tao Huang, Yu-Shu Huang, Yang Zhang, Zhi-Hao Wu, Han-Ping Shi. "Glucose-induced histone lactylation confers metformin resistance in colorectal cancer stem cells". *Nature Communications* 17, 10594 (2026). DOI: [10.1038/s41467-026-77051-9](https://doi.org/10.1038/s41467-026-77051-9). Europe PMC: [PMC13646297](https://europepmc.org/article/PMC/PMC13646297).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at <https://doi.org/10.1038/s41467-026-77051-9> and download its "Source Data" file (`41467_2026_77051_MOESM4_ESM.zip`, under Supplementary information; also on Europe PMC, PMC13646297). In the zip, open `Source Data/Supplementary Figure 4.xlsx`. The reproduced values are in sheet `A`, cells A2:A31 (LG+PBS), B2:B10 (LG+Met), C2:C31 (HG+PBS) and D2:D51 (HG+Met), and in sheet `B`, cells A2:A29, B2:B9, C2:C33 and D2:D48 (same column headers). `Nature-Communications-2026-PMC13646297-10.1038--s41467-026-77051-9-organoid-cd133-ki67.csv` in this repository is a transcription of every value in sheets A, B and C (sheet, cell, column header, value), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13646297-10.1038--s41467-026-77051-9-organoid-cd133-ki67.git
   cd Nature-Communications-2026-PMC13646297-10.1038--s41467-026-77051-9-organoid-cd133-ki67
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`, `np.random.normal`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Sheet A, LG+PBS: 30 of 30 values reproduced (seed 2025, draws 0-29, normal(1.0, 0.2) / LG+PBS mean)
   Sheet A, LG+Met: 9 of 9 values reproduced (seed 2025, draws 30-38, normal(0.6, 0.15) / LG+PBS mean)
   Sheet A, HG+PBS: 30 of 30 values reproduced (seed 2025, draws 39-68, normal(1.0, 0.2) / LG+PBS mean)
   Sheet A, HG+Met: 50 of 50 values reproduced (seed 2025, draws 69-118, normal(1.0, 0.2) / LG+PBS mean)
   Sheet B, LG+PBS: 28 of 28 values reproduced (seed 888, draws 0-27, normal(1.0, 0.2) / LG+PBS mean)
   Sheet B, LG+Met: 8 of 8 values reproduced (seed 888, draws 28-35, normal(0.45, 0.1) / LG+PBS mean)
   Sheet B, HG+PBS: 32 of 32 values reproduced (seed 888, draws 36-67, normal(1.0, 0.2) / LG+PBS mean)
   Sheet B, HG+Met: 47 of 47 values reproduced (seed 888, draws 68-114, normal(1.0, 0.2) / LG+PBS mean)

   234 of 234 values in sheets A and B reproduced at the printed 6 decimals.
   ```
   Success is the last line `234 of 234 ...` and exit status 0. The script writes `compare.csv`, with the published value, the exact generated value before rounding, and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session with NumPy:
   ```python
   import numpy as np
   np.random.seed(2025)
   lg_pbs = np.random.normal(1.0, 0.2, 30)      # sheet A, column LG+PBS (cells A2:A31)
   lg_met = np.random.normal(0.6, 0.15, 9)      # sheet A, column LG+Met (cells B2:B10)
   base = lg_pbs.mean()
   print(np.round(lg_pbs[:3] / base, 6))
   print(np.round(lg_met[:2] / base, 6))
   ```
   It prints `[0.964065 1.126459 0.699556]` and `[0.456596 0.403801]`. These equal sheet A cells A2 (0.964065), A3 (1.126459), A4 (0.699556), B2 (0.456596) and B3 (0.403801).

## Dataset

The Source Data zip holds one workbook per figure. `Supplementary Figure 4.xlsx` has three sheets. Sheets A and B have four columns, `LG+PBS`, `LG+Met`, `HG+PBS` and `HG+Met` (low or high glucose, with PBS or metformin), and beside them three printed comparisons with p-values (cells F1:G3, for example `LG+PBS VS LG+Met` `p＜0.001`). Sheet C has the columns `L`, `L+M`, `H`, `H+M` with cell diameters in µm, also with three p-values.

What the paper says about them:

- Supplementary Figure 4 legend (Supplementary Information, `41467_2026_77051_MOESM1_ESM.pdf`): "(A, B) IF of PDOs from two patients (P1 and P2) cultured under LG or HG with or without Met; co-staining of CD133 (red) and Ki67 (green); DAPI (blue). Quantification of Ki67 mean fluorescence intensity (MFI) in CD133⁺ cells is shown below." and "For A and B, relative Ki67 MFI in CD133⁺ cells was quantified from individual organoids in different Matrigel domes under the indicated treatment conditions. [...] Statistical significance was determined by two-sided two-way ANOVA followed by Tukey's multiple-comparison test for A–D. [...] Source data are provided as a Source Data file."
- Results: "whereas under LG plus metformin both the number of CD133⁺ cells and their Ki67 mean fluorescence intensity were markedly reduced (Fig. S4A – S4B)."
- Data availability: "Source data are provided with this paper." The zip is captioned "Source Data" in the article's supplementary material.
- Statistics and reproducibility: "Formal randomization was not performed."
- Transparent Peer Review file (`41467_2026_77051_MOESM3_ESM.pdf`), authors' response to a reviewer: "Similarly, in PDOs, CD133⁺ cells retained high Ki67 expression under high-glucose plus metformin treatment, whereas Ki67 expression was markedly reduced under low-glucose plus metformin conditions (Fig. S4A, S4B; Lines 253-256)."

The article XML has no sentence containing "simulat"; "random" appears only in "Formal randomization was not performed." and in reference titles.

## Finding

```python
import numpy as np

# Sheet A (Supplementary Fig. 4A, patient P1): one seed, four columns drawn in order
np.random.seed(2025)
lg_pbs = np.random.normal(1.0, 0.2, 30)     # column LG+PBS, cells A2:A31
lg_met = np.random.normal(0.6, 0.15, 9)     # column LG+Met, cells B2:B10
hg_pbs = np.random.normal(1.0, 0.2, 30)     # column HG+PBS, cells C2:C31
hg_met = np.random.normal(1.0, 0.2, 50)     # column HG+Met, cells D2:D51
base = lg_pbs.mean()                        # every value is expressed relative to the LG+PBS mean
sheet_a = {
    "LG+PBS": np.round(lg_pbs / base, 6),
    "LG+Met": np.round(lg_met / base, 6),
    "HG+PBS": np.round(hg_pbs / base, 6),
    "HG+Met": np.round(hg_met / base, 6),
}

# Sheet B (Supplementary Fig. 4B, patient P2): the same steps with seed 888
np.random.seed(888)
lg_pbs = np.random.normal(1.0, 0.2, 28)     # column LG+PBS, cells A2:A29
lg_met = np.random.normal(0.45, 0.1, 8)     # column LG+Met, cells B2:B9
hg_pbs = np.random.normal(1.0, 0.2, 32)     # column HG+PBS, cells C2:C33
hg_met = np.random.normal(1.0, 0.2, 47)     # column HG+Met, cells D2:D48
base = lg_pbs.mean()
sheet_b = {
    "LG+PBS": np.round(lg_pbs / base, 6),
    "LG+Met": np.round(lg_met / base, 6),
    "HG+PBS": np.round(hg_pbs / base, 6),
    "HG+Met": np.round(hg_met / base, 6),
}
```

- **Distributions.** Three groups per sheet are normal with mean 1 and SD 0.2; the LG+Met group is normal(0.6, 0.15) in sheet A and normal(0.45, 0.1) in sheet B. All values are then divided by the mean of that sheet's LG+PBS draws, which is why the LG+PBS columns average exactly 1.000000 (`checks.py`, observation 2). The values are rounded to six decimals; Excel drops trailing zeros, so 17 cells in sheet A and 13 in sheet B show fewer decimals (observation 3).
- **Stream positions.** Each sheet uses one seed and draws 0-118 (sheet A) or 0-114 (sheet B) in order, column by column, with no gaps.
- **Derived values.** The only transformation is the division by the LG+PBS mean, applied to unrounded draws; rounding comes last.
- Neither the article nor the Supplementary Information says these values were simulated.

Run it and check it as described under "How to reproduce".

## Published vs generated values

From `compare.csv` (first two and last value of each column):

| sheet | column | cell | stream position | published | generated, rounded to 6 decimals |
|---|---|---|---|---|---|
| A | LG+PBS | A2 | 0 | 0.964065 | 0.964065 |
| A | LG+PBS | A3 | 1 | 1.126459 | 1.126459 |
| A | LG+PBS | | | (27 more rows in compare.csv) | |
| A | LG+PBS | A31 | 29 | 0.9701 | 0.9701 |
| A | LG+Met | B2 | 30 | 0.456596 | 0.456596 |
| A | LG+Met | B3 | 31 | 0.403801 | 0.403801 |
| A | LG+Met | | | (6 more rows in compare.csv) | |
| A | LG+Met | B10 | 38 | 0.578581 | 0.578581 |
| A | HG+PBS | C2 | 39 | 1.098496 | 1.098496 |
| A | HG+PBS | C3 | 40 | 1.150684 | 1.150684 |
| A | HG+PBS | | | (27 more rows in compare.csv) | |
| A | HG+PBS | C31 | 68 | 0.701747 | 0.701747 |
| A | HG+Met | D2 | 69 | 1.049651 | 1.049651 |
| A | HG+Met | D3 | 70 | 0.700462 | 0.700462 |
| A | HG+Met | | | (47 more rows in compare.csv) | |
| A | HG+Met | D51 | 118 | 0.538187 | 0.538187 |
| B | LG+PBS | A2 | 0 | 0.980859 | 0.980859 |
| B | LG+PBS | A3 | 1 | 1.055093 | 1.055093 |
| B | LG+PBS | | | (25 more rows in compare.csv) | |
| B | LG+PBS | A29 | 27 | 0.928928 | 0.928928 |
| B | LG+Met | B2 | 28 | 0.346817 | 0.346817 |
| B | LG+Met | B3 | 29 | 0.222565 | 0.222565 |
| B | LG+Met | | | (5 more rows in compare.csv) | |
| B | LG+Met | B9 | 35 | 0.459863 | 0.459863 |
| B | HG+PBS | C2 | 36 | 1.052818 | 1.052818 |
| B | HG+PBS | C3 | 37 | 0.900112 | 0.900112 |
| B | HG+PBS | | | (29 more rows in compare.csv) | |
| B | HG+PBS | C33 | 67 | 0.809389 | 0.809389 |
| B | HG+Met | D2 | 68 | 1.239698 | 1.239698 |
| B | HG+Met | D3 | 69 | 1.065824 | 1.065824 |
| B | HG+Met | | | (44 more rows in compare.csv) | |
| B | HG+Met | D48 | 114 | 1.189754 | 1.189754 |

## Supplementary Figure 4 compared with the Source Data

Supplementary Figure 4 (page 4 of the Supplementary Information PDF) is vector graphics. `extract_figure_points.py` reads every plotted dot and converts it to axis units with each panel's own labelled ticks; `checks.py` pairs dots with sheet values of the same group, each dot used once, within 0.15 pt on the page (the dot centres are stored in steps of about 0.1 pt). Group sizes in brackets are LG+PBS, LG+Met, HG+PBS, HG+Met.

| panel | Source Data sheet | dots plotted | values in the sheet | values with a dot within tolerance | tolerance |
|---|---|---|---|---|---|
| S4A | A | 111 (28, 8, 28, 47) | 119 (30, 9, 30, 50) | 20 | ±0.0022 |
| S4B | B | 118 (30, 9, 32, 47) | 115 (28, 8, 32, 47) | 20 | ±0.0022 |
| S4C | C | 155 (47, 28, 46, 34) | 155 (47, 28, 46, 34) | 155 | ±0.0165 µm |
| S4D | none | 151 (49, 23, 44, 35) | 0 | - | ±0.0165 µm |

- **4A (P1, relative Ki67 MFI): does not plot sheet A.** Every group has fewer dots than the sheet has values. 20 of 119 values have a dot within ±0.0022, fewer than the 29 that sheet B's unrelated values reach against the same panel (`checks.py`, observation 5). The LG+Met dots lie lower than the sheet: median 0.426 against 0.544; the 9 sheet values run from 0.404 to 0.700, the 8 dots from 0.267 to 0.528. The HG+Met median is 1.078 in the figure and 0.956 in the sheet.
- **4B (P2, relative Ki67 MFI): does not plot sheet B.** The LG+PBS and LG+Met groups have two and one more dots than the sheet has values, and 20 of 115 values have a dot within ±0.0022 (25 for sheet A against the same panel). The LG+PBS median is 1.052 in the figure and 1.001 in the sheet. The sheet's largest HG+PBS value, 1.667, lies above the panel's highest HG+PBS dot (1.438).
- **4C (P1, cell diameter): plots sheet C exactly.** All 155 values of sheet C have their own dot, with the same group sizes.
- **4D (P2, cell diameter):** the Source Data file has no sheet for this panel.
- The LG+PBS dots of panels A and B average 0.999 in both panels (`checks.py`, observation 5), as relative values normalised to that group would. `figure_seed_search.py` found that they are not the first 28 or 30 draws of any NumPy seed from 0 to 199,999 under any normal(m, s) / mean recipe. The smallest root-mean-square difference was 0.061 (panel A) and 0.070 (panel B), against about 0.01 for a match (`screen/figure_seed_search.txt`).

## Figure overlays

In each image the left half is the published panel and the right half has the sheet's values drawn on top: a short horizontal line at each value's height across its group's column (red: a cell `replay.py` reproduces; blue: a sheet-C value), with the sheet's median (open diamond) and quartiles (black bars) recomputed by the (n+1)p method.

![Fig. S4A: published, and with the Source Data sheet A values drawn on top](overlays/figure_S4a_overlay.png)

Supplementary Fig. 4A of Li et al. 2026 (CC BY 4.0), with the Source Data sheet A values drawn on top.

![Fig. S4B: published, and with the Source Data sheet B values drawn on top](overlays/figure_S4b_overlay.png)

Supplementary Fig. 4B of Li et al. 2026 (CC BY 4.0), with the Source Data sheet B values drawn on top.

![Fig. S4C: published, and with the Source Data sheet C values drawn on top](overlays/figure_S4c_overlay.png)

Supplementary Fig. 4C of Li et al. 2026 (CC BY 4.0), with the Source Data sheet C values drawn on top.

## Blocks by seed

NumPy's legacy generator, two seeds, one per sheet; each sheet's four columns are consecutive blocks of one stream.

| seed | generator | blocks | cells | draws used | where |
|---|---|---|---|---|---|
| 2025 | NumPy `RandomState`, `normal` | 4 | 119 | 0-118 | sheet A: LG+PBS A2:A31 (draws 0-29); LG+Met B2:B10 (draws 30-38); HG+PBS C2:C31 (draws 39-68); HG+Met D2:D51 (draws 69-118) |
| 888 | NumPy `RandomState`, `normal` | 4 | 115 | 0-114 | sheet B: LG+PBS A2:A29 (draws 0-27); LG+Met B2:B9 (draws 28-35); HG+PBS C2:C33 (draws 36-67); HG+Met D2:D48 (draws 68-114) |
| **total** | | 8 | 234 | | |

No draw is skipped: in both sheets the stream is used from its first draw to the last value, in column order.

## Supporting observations

`python checks.py` prints these, numbered as here:

1. **Spread.** SD/mean per group is 0.173, 0.179, 0.213, 0.210 in sheet A and 0.131, 0.242, 0.220, 0.192 in sheet B, around the recipe's 0.2 (0.25 and 0.22 for the LG+Met groups).
2. **Normalisation.** The LG+PBS columns of sheets A and B average 1.0000000.
3. **Rounding.** Sheet A: 102 values with 6 decimals, 15 with 5, 2 with 4; sheet B: 102, 12 and 1. Sheet C: 141 values with one decimal, 13 whole numbers and one value with two decimals.
4. **p-values.** Tukey-Kramer comparisons of the four groups (scipy) give, for `LG+PBS VS HG+PBS`, 0.889 from sheet A's values (printed `p=0.527`) and 0.594 from sheet B's (printed `p=0.938`). The same test on the dots read from panels 4A and 4B gives 0.523 and 0.959. The authors' exact test may differ from this one: for sheet C, whose values the figure plots exactly, the printed p-values (0.904, 0.809, 0.999) also differ from the recomputed ones (0.9998, 0.923, 0.997). So these numbers do not settle which values the printed p-values were computed from.
5. **Figure against file.** The per-group counts and medians behind the table above, also written to `figure_comparison.csv`.
6. **Sheet C.** Cell C8 (`H`) holds 12.63, the only two-decimal value in the sheet.

## Not explained

- **Sheet C (cell diameter, 155 values)** is not reproduced by any generator. `rngdetect screen` (CPU, standard index, one column per file) found no match in any of its four columns (`screen/`). A `--deep` screen of two of the columns stopped at its 600 s limit with no match found by then; the deep screen of sheet C was not completed.
- **Panels 4A and 4B plot other numbers than sheets A and B.** The dots have other group sizes and other values, and their source is not in the Source Data file. The dots could not be tied to a seed (see above), but only one recipe family and the first draws were searched.
- **Panel 4D** has no sheet in the Source Data file.
- The replay kit's note that block F1B2 (sheet A, LG+PBS) was "printed as floor()" is a side effect of fitting each column separately. With the division by the LG+PBS mean, every cell is round() to six decimals.

## Open checks

- Whether the printed p-values in sheets A, B and C come from the plotted values, the file values or other numbers needs the authors' exact test settings (Prism two-way ANOVA options).
- The Source Data zip has 36 other workbooks and SVG files. The screen flagged only this one; they were not examined further here.
- No earlier version of this work (preprint or thesis) was searched beyond the peer review file. The peer review file shows that the Supplementary Figure 4 analyses were cited in the authors' response to a reviewer.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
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
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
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
| F1B1 | Supplementary Figure 4.xlsx [A] | `np.random.seed(2025)`, then `np.random.normal(0.9822142, 0.1964428, 119)` | — | 69–118 | 50 of 50 |
| F1B2 | Supplementary Figure 4.xlsx [A] | `np.random.seed(2025)`, then `np.random.normal(0.98221467, 0.19644283, 30)` | — | 0–29 | 30 of 30 |
| F1B3 | Supplementary Figure 4.xlsx [A] | `np.random.seed(2025)`, then `np.random.normal(0.9822141, 0.1964428, 69)` | — | 39–68 | 30 of 30 |
| F1B4 | Supplementary Figure 4.xlsx [A] | `np.random.seed(2025)`, then `np.random.normal(0.5893284, 0.1473322, 39)` | — | 30–38 | 9 of 9 |
| F2B1 | Supplementary Figure 4.xlsx [B] | `np.random.seed(888)`, then `np.random.normal(1.01668771, 0.20333755, 115)` | — | 68–114 | 47 of 47 |
| F2B2 | Supplementary Figure 4.xlsx [B] | `np.random.seed(888)`, then `np.random.normal(1.01668774, 0.2033375, 68)` | — | 36–67 | 32 of 32 |
| F2B3 | Supplementary Figure 4.xlsx [B] | `np.random.seed(888)`, then `np.random.normal(1.0166877, 0.2033376, 28)` | — | 0–27 | 28 of 28 |
| F2B4 | Supplementary Figure 4.xlsx [B] | `np.random.seed(888)`, then `np.random.normal(0.45751, 0.101669, 36)` | — | 28–35 | 8 of 8 |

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
| `Nature-Communications-2026-PMC13646297-10.1038--s41467-026-77051-9-organoid-cd133-ki67.csv` | every value of sheets A, B and C of `Supplementary Figure 4.xlsx`: sheet, cell, column header, value |
| `replay.py` | regenerates sheets A and B with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | sheet, cell, column, stream position, published, generated (unrounded), diff |
| `checks.py` | statistics, rounding, p-values and the figure comparison; writes `figure_comparison.csv` |
| `extract_figure_points.py` | reads the 535 plotted dots of Supplementary Fig. 4A-D from the Supplementary Information PDF; writes `figure_points.csv` |
| `figure_points.csv` | panel, group, dot centre on the page (pt) and value in axis units |
| `figure_comparison.csv` | per panel and group: dots, sheet values, values matched, medians and quartiles |
| `make_overlays.py`, `overlays/` | draws the sheet values on panels 4A, 4B and 4C |
| `figure_seed_search.py` | searches NumPy seeds 0-199,999 for the LG+PBS dots of panels 4A and 4B; writes `screen/figure_seed_search.txt` |
| `readme_tables.py` | prints this README's tables from `compare.csv` and `figure_comparison.csv` |
| `screen/` | the four sheet C columns as screened and the screen's output; `figure_seed_search.txt` |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

The PDFs (article, Supplementary Information, peer review file) go in `sources/`, which is not committed. Download `41467_2026_77051_MOESM1_ESM.pdf` (Supplementary Information, 1.2 GB) from the article page to run `extract_figure_points.py` and `make_overlays.py`.

## Run

```
pip install -r requirements.txt
python replay.py
python extract_figure_points.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was supported by the National Key Research and Development Program (No. 2022YFC2009600) to Dr. Hanping Shi."
