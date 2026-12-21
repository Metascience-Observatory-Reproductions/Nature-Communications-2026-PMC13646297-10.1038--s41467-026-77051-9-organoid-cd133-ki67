"""Print the README's tables (markdown) from compare.csv and figure_comparison.csv."""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))

print("## Published vs generated (first two and last value of each column)\n")
print("| sheet | column | cell | stream position | published | generated, rounded to 6 decimals |")
print("|---|---|---|---|---|---|")
by_col = defaultdict(list)
for r in rows:
    by_col[(r["sheet"], r["column"])].append(r)
for (s, c), rs in by_col.items():
    for i, r in enumerate(rs):
        if i < 2 or i == len(rs) - 1:
            print(f"| {s} | {c} | {r['cell']} | {r['stream_position']} | {r['published']} | "
                  f"{round(float(r['generated']), 6)} |")
        elif i == 2:
            print(f"| {s} | {c} | | | ({len(rs) - 3} more rows in compare.csv) | |")

print("\n## Blocks by seed\n")
print("| seed | generator | blocks | cells | draws used | where |")
print("|---|---|---|---|---|---|")
seeds = {"A": 2025, "B": 888}
tot_b = tot_c = 0
for s, seed in seeds.items():
    cols = [(c, rs) for (sh, c), rs in by_col.items() if sh == s]
    n = sum(len(rs) for _, rs in cols)
    lo = min(int(r["stream_position"]) for _, rs in cols for r in rs)
    hi = max(int(r["stream_position"]) for _, rs in cols for r in rs)
    where = "; ".join(f"{c} {rs[0]['cell']}:{rs[-1]['cell']} (draws {rs[0]['stream_position']}-{rs[-1]['stream_position']})"
                      for c, rs in cols)
    print(f"| {seed} | NumPy `RandomState`, `normal` | {len(cols)} | {n} | {lo}-{hi} | sheet {s}: {where} |")
    tot_b += len(cols)
    tot_c += n
print(f"| **total** | | {tot_b} | {tot_c} | | |")

print("\n## Figure comparison\n")
print("| panel | Source Data sheet | dots plotted | values in the sheet | values with a dot within tolerance | tolerance |")
print("|---|---|---|---|---|---|")
agg = {}
for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")):
    if r["sheet"] and r["panel"][-1] != r["sheet"]:
        continue
    a = agg.setdefault(r["panel"], [r["sheet"], 0, 0, 0, r["tolerance_axis_units"], []])
    a[1] += int(r["dots"])
    a[2] += int(r["file_values"])
    a[3] += int(r["matched_within_tol"])
    a[5].append(f"{r['dots']}/{r['file_values']}")
for p, (s, d, v, m, tol, per) in agg.items():
    unit = " µm" if p in ("S4C", "S4D") else ""
    print(f"| {p} | {s or 'none'} | {d} ({', '.join(x.split('/')[0] for x in per)}) | "
          f"{v} ({', '.join(x.split('/')[1] for x in per)}) | {m if s else '-'} | ±{tol}{unit} |")
