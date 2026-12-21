"""Do the LG+PBS dots plotted in Supplementary Fig. 4A and 4B follow the Source Data recipe with another seed?

The dots' drawing order does not keep the values' order, so this compares sorted values. For each
NumPy legacy seed 0-199,999 it takes the first n standard-normal draws (n = 28 dots in panel A,
30 in panel B), sorts and standardises them (mean 0, SD 1), and compares them with the sorted,
standardised dot values. Standardising removes the mean, the SD and the division by the group
mean, so any normal(m, s) / mean recipe on the first n draws is covered.

A seed that produced the dots would leave a root-mean-square difference of about 0.01 (the dots'
reading precision, about 0.002 in axis units, over an SD near 0.2). The script prints the best
seed for each panel and writes the result to screen/figure_seed_search.txt.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N_SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000


def standardised_sorted(v):
    v = np.sort(np.asarray(v, float))
    return (v - v.mean()) / v.std()


dots = defaultdict(list)
for r in csv.DictReader(open(HERE / "figure_points.csv", encoding="utf-8")):
    if r["group"] == "LG+PBS" and r["panel"] in "AB":
        dots[r["panel"]].append(float(r["value"]))
target = {p: standardised_sorted(v) for p, v in dots.items()}
best = {p: (np.inf, -1) for p in target}
for seed in range(N_SEEDS):
    z = np.random.RandomState(seed).standard_normal(30)
    for p, t in target.items():
        rms = float(np.sqrt(np.mean((standardised_sorted(z[:len(t)]) - t) ** 2)))
        if rms < best[p][0]:
            best[p] = (rms, seed)
lines = [f"Seeds 0-{N_SEEDS - 1}, NumPy RandomState, first n standard-normal draws against the sorted LG+PBS dots:"]
for p, (rms, seed) in sorted(best.items()):
    lines.append(f"  panel S4{p} ({len(target[p])} dots): smallest RMS difference {rms:.3f} (seed {seed}); "
                 f"a match would give about 0.01")
print("\n".join(lines))
(HERE / "screen").mkdir(exist_ok=True)
(HERE / "screen" / "figure_seed_search.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
