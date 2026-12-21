"""Consistency checks on Supplementary Figure 4 that need no random-number generator.

Reads the transcribed Source Data (the repository CSV) and the dots read from the published figure
(figure_points.csv, written by extract_figure_points.py), prints numbered observations and writes
figure_comparison.csv (one row per panel and group).
"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import tukey_hsd

HERE = Path(__file__).resolve().parent
NAME = "Nature-Communications-2026-PMC13646297-10.1038--s41467-026-77051-9-organoid-cd133-ki67"
GROUPS = ["LG+PBS", "LG+Met", "HG+PBS", "HG+Met"]
SHEET_COLUMNS = {"A": GROUPS, "B": GROUPS, "C": ["L", "L+M", "H", "H+M"]}   # headers in the file
# p-values printed in columns F:G of each sheet (cells G1, G2, G3)
PRINTED_P = {"A": ["p<0.001", "p>0.999", "p=0.527"], "B": ["p<0.001", "p>0.999", "p=0.938"],
             "C": ["p=0.904", "p=0.809", "p=0.999"]}
COMPARISONS = [("LG+PBS", "LG+Met"), ("HG+PBS", "HG+Met"), ("LG+PBS", "HG+PBS")]
# Matching tolerance: 0.15 pt on the page (dot centres are stored at about 0.1 pt steps),
# converted to axis units with each panel's scale (67.8 / 67.3 pt per unit in A / B, 9.11 pt per um in C, D)
TOL_PT = 0.15
PT_PER_UNIT = {"A": 67.810, "B": 67.332, "C": 9.111, "D": 9.112}

sheet = defaultdict(list)
for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
    sheet[(r["sheet"], GROUPS[SHEET_COLUMNS[r["sheet"]].index(r["column"])])].append(float(r["value"]))
sheet = {k: np.array(v) for k, v in sheet.items()}
fig = defaultdict(list)
for r in csv.DictReader(open(HERE / "figure_points.csv", encoding="utf-8")):
    fig[(r["panel"], r["group"])].append(float(r["value"]))
fig = {k: np.array(v) for k, v in fig.items()}


def one_to_one(a, b, tol):
    """Number of pairs (one value of a, one of b, each used once) within tol, closest pairs first."""
    pairs = sorted((abs(x - y), i, j) for i, x in enumerate(a) for j, y in enumerate(b) if abs(x - y) <= tol)
    used_a, used_b, n = set(), set(), 0
    for _, i, j in pairs:
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            n += 1
    return n


def tukey(groups):
    p = tukey_hsd(*groups).pvalue
    return [p[GROUPS.index(a), GROUPS.index(b)] for a, b in COMPARISONS]


k = 0


def obs(text):
    global k
    k += 1
    print(f"\n{k}. {text}")


obs("Group sizes, means and SD/mean of each column (Source Data sheets A, B, C):")
for s in "ABC":
    print(f"   sheet {s}: " + "; ".join(
        f"{g} n={len(sheet[(s, g)])} mean={sheet[(s, g)].mean():.6f} SD/mean={sheet[(s, g)].std(ddof=1) / sheet[(s, g)].mean():.3f}"
        for g in GROUPS))

obs("Sheets A and B are expressed relative to the LG+PBS mean: their LG+PBS columns average")
for s in "AB":
    print(f"   sheet {s}: {sheet[(s, 'LG+PBS')].mean():.7f}")

obs("Rounding: number of decimals printed in each sheet (values with trailing zeros dropped by Excel):")
for s in "ABC":
    dec = defaultdict(int)
    for g in GROUPS:
        for v in sheet[(s, g)]:
            t = repr(float(v))
            dec[len(t.split(".")[1]) if "." in t and t.split(".")[1] != "0" else 0] += 1
    print(f"   sheet {s}: " + ", ".join(f"{n} values with {d} decimals" for d, n in sorted(dec.items())))

obs("Printed p-values (cells G1:G3) and Tukey-Kramer p-values recomputed from the values (all four groups, "
    "scipy.stats.tukey_hsd; the legend names two-way ANOVA followed by Tukey's test):")
for s in "ABC":
    p_file = tukey([sheet[(s, g)] for g in GROUPS])
    print(f"   sheet {s} values:")
    for (a, b), pr, pf in zip(COMPARISONS, PRINTED_P[s], p_file):
        print(f"      {a} vs {b}: printed {pr}; from the sheet's values {pf:.4g}")
for p in "ABCD":
    pd = tukey([fig[(p, g)] for g in GROUPS])
    print(f"   figure panel {p} dots (values read from the PDF): " +
          "; ".join(f"{a} vs {b} {v:.4g}" for (a, b), v in zip(COMPARISONS, pd)))

obs("Published figure (Supplementary Information page 4) against the Source Data, per panel and group. "
    f"A file value 'has a dot' when a plotted dot of the same group lies within {TOL_PT} pt "
    "(converted to axis units), pairing each dot with at most one value:")
rows = []
for panel, s in [("A", "A"), ("B", "B"), ("C", "C"), ("D", None), ("A", "B"), ("B", "A")]:
    tol = TOL_PT / PT_PER_UNIT[panel]
    for g in GROUPS:
        dots = fig[(panel, g)]
        vals = sheet.get((s, g), np.array([])) if s else np.array([])
        m = one_to_one(vals, dots, tol) if len(vals) else 0
        rows.append({"panel": f"S4{panel}", "sheet": s or "", "group": g, "dots": len(dots), "file_values": len(vals),
                     "reproduced_cells": len(vals) if s in ("A", "B") else 0, "matched_within_tol": m,
                     "tolerance_axis_units": f"{tol:.4f}",
                     "mean_dots": f"{dots.mean():.3f}", "min_dots": f"{dots.min():.3f}", "max_dots": f"{dots.max():.3f}",
                     "min_file": f"{vals.min():.3f}" if len(vals) else "", "max_file": f"{vals.max():.3f}" if len(vals) else "",
                     "median_dots": f"{np.median(dots):.3f}", "median_file": f"{np.median(vals):.3f}" if len(vals) else "",
                     "q1_dots": f"{np.percentile(dots, 25, method='weibull'):.3f}", "q3_dots": f"{np.percentile(dots, 75, method='weibull'):.3f}",
                     "q1_file": f"{np.percentile(vals, 25, method='weibull'):.3f}" if len(vals) else "",
                     "q3_file": f"{np.percentile(vals, 75, method='weibull'):.3f}" if len(vals) else ""})
for r in rows:
    if r["sheet"]:
        print(f"   panel {r['panel']} vs sheet {r['sheet']}, {r['group']}: {r['dots']} dots, {r['file_values']} values, "
              f"{r['matched_within_tol']} matched (+/-{r['tolerance_axis_units']}); median dots {r['median_dots']}, "
              f"file {r['median_file']}; range dots {r['min_dots']}-{r['max_dots']}, file {r['min_file']}-{r['max_file']}; "
              f"mean dots {r['mean_dots']}")
    else:
        print(f"   panel {r['panel']}, {r['group']}: {r['dots']} dots; no Source Data sheet")
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
tot = defaultdict(lambda: [0, 0, 0])
for r in rows:
    key = (r["panel"], r["sheet"])
    tot[key][0] += r["dots"]
    tot[key][1] += r["file_values"]
    tot[key][2] += r["matched_within_tol"]
print("   totals: " + "; ".join(f"panel {p} vs sheet {s or '-'}: {d} dots, {v} values, {m} matched"
                                 for (p, s), (d, v, m) in tot.items()))

obs("Sheet C contains one value printed with two decimals among one-decimal values:")
for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
    if r["sheet"] == "C" and len(r["value"].split(".")[-1]) > 1 and "." in r["value"]:
        print(f"   sheet C cell {r['cell']} ({r['column']}): {r['value']}")
