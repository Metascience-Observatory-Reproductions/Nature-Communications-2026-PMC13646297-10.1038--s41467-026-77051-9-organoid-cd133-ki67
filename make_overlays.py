"""Draw the Source Data values of Supplementary Figure 4 on the published box plots.

For panels A, B (relative Ki67 MFI; sheets A, B) and C (cell diameter; sheet C) this script
renders the plot from page 4 of the Supplementary Information PDF (vector graphics) and writes
overlays/figure_S4<panel>_overlay.png with two panels:
  left:  the figure as published;
  right: the same figure with the sheet's values drawn on it in the figure's own coordinates:
         a short horizontal dash at each value's height across its group's column (red: a cell
         replay.py reproduces; blue: another value of the sheet), and the median and quartiles
         recomputed from the sheet as open black diamonds and caps.
The y calibration comes from the panel's own labelled tick marks (as in extract_figure_points.py).
Titles give the agreement counted by checks.py (figure_comparison.csv). Panel D has no sheet in
the Source Data file and gets no overlay.

Needs PyMuPDF, NumPy and matplotlib. The PDF is not redistributed: download it to sources/.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_figure_points import PAGE, PDF, axes, panel_name  # noqa: E402

HERE = Path(__file__).resolve().parent
NAME = "Nature-Communications-2026-PMC13646297-10.1038--s41467-026-77051-9-organoid-cd133-ki67"
OUT = HERE / "overlays"
ZOOM = 6                       # pixels per pt
GROUPS = ["LG+PBS", "LG+Met", "HG+PBS", "HG+Met"]
SHEET_COLUMNS = {"A": GROUPS, "B": GROUPS, "C": ["L", "L+M", "H", "H+M"]}
SHOW_TICK_MARKS = "--ticks" in sys.argv     # calibration check: a mark at every labelled tick value
UNITS = {"A": "", "B": "", "C": " µm"}


def main():
    OUT.mkdir(exist_ok=True)
    doc = fitz.open(PDF)
    page = doc[PAGE - 1]
    reproduced = {(r["sheet"], r["cell"]) for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))
                  if r["diff"] == "0" or abs(float(r["published"]) - round(float(r["generated"]), 6)) == 0}
    values = defaultdict(list)       # (sheet, group) -> [(value, reproduced?)]
    for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
        g = GROUPS[SHEET_COLUMNS[r["sheet"]].index(r["column"])]
        values[(r["sheet"], g)].append((float(r["value"]), (r["sheet"], r["cell"]) in reproduced))
    dots_x = defaultdict(list)
    for r in csv.DictReader(open(HERE / "figure_points.csv", encoding="utf-8")):
        dots_x[(r["panel"], r["group"])].append(float(r["x_pt"]))
    comp = defaultdict(lambda: [0, 0, 0, ""])
    for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")):
        if r["panel"][-1] == r["sheet"]:
            c = comp[r["sheet"]]
            c[0] += int(r["dots"])
            c[1] += int(r["file_values"])
            c[2] += int(r["matched_within_tol"])
            c[3] = r["tolerance_axis_units"]

    for ax_info in axes(page):
        panel = panel_name(ax_info, page)
        if panel not in comp:
            continue
        ys = np.array([t[0] for t in ax_info["ticks"]])
        vals = np.array([t[1] for t in ax_info["ticks"]])
        slope, icept = np.polyfit(vals, ys, 1)            # page y = icept + slope * value
        to_y = lambda v: icept + slope * v               # noqa: E731
        x0 = ax_info["x"]
        clip = fitz.Rect(x0 - 62, ys.min() - 10, x0 + 140, ys.max() + 22)
        pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3]
        px = lambda x: (x - clip.x0) * ZOOM               # noqa: E731
        py = lambda y: (y - clip.y0) * ZOOM               # noqa: E731

        fig, axs = plt.subplots(1, 2, figsize=(2 * pix.w / 150, pix.h / 150 + 1.3), dpi=150)
        for a in axs:
            a.imshow(img)
            a.set_axis_off()
        axs[0].set_title("as published", fontsize=8)
        a = axs[1]
        for g in GROUPS:
            xs = dots_x[(panel, g)]
            xl, xr = min(xs) - 1.0, max(xs) + 1.0
            vs = values[(panel, g)]
            for v, rep in vs:
                a.plot([px(xl), px(xr)], [py(to_y(v))] * 2, color="red" if rep else "blue", lw=0.7, alpha=0.8)
            arr = np.array([v for v, _ in vs])
            xc = px((xl + xr) / 2)
            q1, med, q3 = np.percentile(arr, [25, 50, 75], method="weibull")   # GraphPad Prism quartiles, (n+1)p
            a.plot([xc], [py(to_y(med))], marker="D", mfc="none", mec="black", ms=6, mew=1.2)
            for q in (q1, q3):
                a.plot([xc - 22, xc + 22], [py(to_y(q))] * 2, color="black", lw=1.4)
            a.plot([xc, xc], [py(to_y(q1)), py(to_y(q3))], color="black", lw=0.8, ls=":")
        if SHOW_TICK_MARKS:
            for v in vals:
                a.plot([px(x0 - 8), px(x0)], [py(to_y(v))] * 2, color="lime", lw=2)
        is_rep = any(rep for g in GROUPS for _, rep in values[(panel, g)])
        handles = [plt.Line2D([], [], color="red" if is_rep else "blue", lw=1.2,
                              label=("sheet value reproduced by replay.py" if is_rep else "sheet value")),
                   plt.Line2D([], [], marker="D", mfc="none", mec="black", ls="none", label="median of the sheet's values"),
                   plt.Line2D([], [], color="black", lw=1.4, label="quartiles of the sheet's values")]
        fig.legend(handles=handles, loc="lower center", fontsize=7, ncol=3, frameon=False)
        a.set_title(f"with Source Data sheet {panel} drawn on top", fontsize=8)
        d, n, m, tol = comp[panel]
        what = "relative Ki67 MFI" if panel in "AB" else "cell diameter"
        fig.suptitle(f"Supplementary Fig. 4{panel} ({what}): {m} of {n} sheet-{panel} values have a plotted dot "
                     f"within ±{tol}{UNITS[panel]}; {d} dots plotted", fontsize=9)
        fig.tight_layout(rect=(0, 0.06, 1, 1))
        path = OUT / f"figure_S4{panel.lower()}_overlay.png"
        fig.savefig(path)
        plt.close(fig)
        print(f"wrote {path.relative_to(HERE)}")


if __name__ == "__main__":
    main()
