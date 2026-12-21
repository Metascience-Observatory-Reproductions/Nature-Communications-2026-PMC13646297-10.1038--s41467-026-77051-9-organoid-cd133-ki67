"""Regenerate sheets A and B of the Source Data file `Supplementary Figure 4.xlsx` with NumPy.

Each sheet holds four columns of relative Ki67 MFI values (LG+PBS, LG+Met, HG+PBS, HG+Met).
For each sheet the program seeds NumPy's legacy generator once, draws the four columns in order
with np.random.normal, divides every value by the mean of the LG+PBS column and rounds to six
decimals:

    sheet A: seed 2025, normal(1, 0.2) x 30, normal(0.6, 0.15) x 9,  normal(1, 0.2) x 30, normal(1, 0.2) x 50
    sheet B: seed 888,  normal(1, 0.2) x 28, normal(0.45, 0.1) x 8,  normal(1, 0.2) x 32, normal(1, 0.2) x 47

The script compares every generated value, rounded to 6 decimals, with the transcribed cell in
the CSV, writes compare.csv (generated = the exact value before rounding) and exits non-zero on
any mismatch.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Nature-Communications-2026-PMC13646297-10.1038--s41467-026-77051-9-organoid-cd133-ki67"

# (column header, mean, sd, number of values), in the order the values are drawn
RECIPES = {
    "A": (2025, [("LG+PBS", 1.0, 0.2, 30), ("LG+Met", 0.6, 0.15, 9),
                 ("HG+PBS", 1.0, 0.2, 30), ("HG+Met", 1.0, 0.2, 50)]),
    "B": (888, [("LG+PBS", 1.0, 0.2, 28), ("LG+Met", 0.45, 0.1, 8),
                ("HG+PBS", 1.0, 0.2, 32), ("HG+Met", 1.0, 0.2, 47)]),
}


def generate(sheet):
    """{column: (first stream position, unrounded values)} for one sheet."""
    seed, groups = RECIPES[sheet]
    np.random.seed(seed)
    raw, pos = {}, 0
    for name, mean, sd, n in groups:
        raw[name] = (pos, np.random.normal(mean, sd, n))
        pos += n
    base = raw["LG+PBS"][1].mean()          # every value is expressed relative to the LG+PBS mean
    return {name: (p, v / base) for name, (p, v) in raw.items()}


def main():
    published = {}
    for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
        published.setdefault((r["sheet"], r["column"]), []).append(r)
    out, ok, n = [], 0, 0
    for sheet in RECIPES:
        gen = generate(sheet)
        for name, mean, sd, size in RECIPES[sheet][1]:
            pos0, vals = gen[name]
            pub = published[(sheet, name)]
            if len(pub) != size:
                sys.exit(f"sheet {sheet} column {name}: {len(pub)} published values, recipe draws {size}")
            k = 0
            for i, (r, g) in enumerate(zip(pub, vals)):
                p = float(r["value"])
                d = p - float(g)
                match = round(float(g), 6) == p
                k += match
                out.append({"sheet": sheet, "cell": r["cell"], "column": name, "n_in_column": i + 1,
                            "stream_position": pos0 + i, "published": r["value"], "generated": repr(float(g)),
                            "diff": "0" if d == 0 else f"{d:.2e}"})
            print(f"Sheet {sheet}, {name}: {k} of {size} values reproduced "
                  f"(seed {RECIPES[sheet][0]}, draws {pos0}-{pos0 + size - 1}, normal({mean}, {sd}) / LG+PBS mean)")
            ok += k
            n += size
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"\n{ok} of {n} values in sheets A and B reproduced at the printed 6 decimals.")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
