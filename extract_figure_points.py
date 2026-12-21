"""Read the plotted dots of Supplementary Figure 4A-D from the Supplementary Information PDF.

Supplementary Figure 4 (page 4 of 41467_2026_77051_MOESM1_ESM.pdf) is vector graphics. Each of
its four box plots (A, B: relative Ki67 MFI; C, D: cell diameter) has a y axis drawn as one PDF
path: a vertical line plus short horizontal tick marks (five labelled 0.0-2.0 in A and B, four
labelled 5-20 in C and D). Every
plotted dot is a small filled black circle (four Bezier curves, about 1.3-1.4 pt wide).

This script
  1. finds the four y axes, their tick marks and the tick labels printed beside them,
  2. takes every dot inside each plot, converts its centre to axis units with that panel's own
     ticks (linear axis), and assigns it to one of the four groups by its horizontal position,
  3. writes figure_points.csv (panel, group, dot centre in PDF points, value in axis units).

Needs PyMuPDF. The PDF (1.2 GB) is not redistributed: download it to sources/ (see README).
"""
import csv
from pathlib import Path

import fitz
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "41467_2026_77051_MOESM1_ESM.pdf"
PAGE = 4                     # 1-based page of Supplementary Figure 4
GROUPS = ["LG+PBS", "LG+Met", "HG+PBS", "HG+Met"]   # left to right: Met -, +, -, + under LG then HG
PLOT_WIDTH = 140.0           # pt to the right of the y axis that belong to one plot


def axes(page):
    """Each y axis: x of the axis line and [(tick y, tick value)] from the labels beside it."""
    words = page.get_text("words")
    out = []
    for g in page.get_drawings():
        items = g["items"]
        if len(items) not in (5, 6) or any(it[0] != "l" for it in items):
            continue
        spine = items[0]
        if abs(spine[1].x - spine[2].x) > 0.01 or abs(spine[1].y - spine[2].y) < 100:
            continue
        ticks = []
        for it in items[1:]:
            y = it[1].y
            x_left = min(it[1].x, it[2].x)
            lab = [w for w in words if abs((w[1] + w[3]) / 2 - y) < 3 and x_left - 20 < w[2] < x_left + 1]
            ticks.append((y, float(lab[0][4])))
        out.append({"x": spine[1].x, "ticks": sorted(ticks)})
    return out


def panel_name(ax, page):
    """Panel letter: A/B (top row, Ki67) or C/D (bottom row, cell diameter), left or right column."""
    top = ax["ticks"][0][0] < page.rect.height / 2
    left = ax["x"] < page.rect.width / 2
    return {(True, True): "A", (True, False): "B", (False, True): "C", (False, False): "D"}[(top, left)]


def main():
    doc = fitz.open(PDF)
    page = doc[PAGE - 1]
    dots = []
    for g in page.get_drawings():
        r = g["rect"]
        if g["type"] == "fs" and r.width < 1.6 and r.height < 1.6 and len(g["items"]) == 4 \
                and all(it[0] == "c" for it in g["items"]):
            dots.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    rows = []
    for ax in sorted(axes(page), key=lambda a: panel_name(a, page)):
        name = panel_name(ax, page)
        ys = np.array([t[0] for t in ax["ticks"]])
        vals = np.array([t[1] for t in ax["ticks"]])
        slope, icept = np.polyfit(ys, vals, 1)            # value = icept + slope * y (the labelled ticks)
        resid = np.abs(icept + slope * ys - vals).max()
        lo, hi = ys.min() - 3, ys.max() + 3
        pts = [(x, y) for x, y in dots if ax["x"] < x < ax["x"] + PLOT_WIDTH and lo < y < hi]
        # groups: the four dot columns, split at the three widest gaps in x
        xs = np.sort([p[0] for p in pts])
        cuts = np.sort(xs[np.argsort(np.diff(xs))[-3:]])
        for x, y in pts:
            k = int(np.searchsorted(cuts, x, side="left"))
            rows.append({"panel": name, "group": GROUPS[k], "x_pt": f"{x:.3f}", "y_pt": f"{y:.3f}",
                         "value": f"{icept + slope * y:.5f}"})
        print(f"Panel {name}: {len(pts)} dots; ticks {list(vals)}; "
              f"1 unit = {abs(1 / slope):.3f} pt; tick fit residual {resid:.1e}")
    rows.sort(key=lambda r: (r["panel"], GROUPS.index(r["group"]), -float(r["y_pt"])))
    with open(HERE / "figure_points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} dots written to figure_points.csv")


if __name__ == "__main__":
    main()
