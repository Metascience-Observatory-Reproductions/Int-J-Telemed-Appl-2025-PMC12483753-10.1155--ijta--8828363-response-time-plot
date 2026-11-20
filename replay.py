"""Regenerate the 50 plotted response times of Fig. 8 with NumPy and compare them with the figure.

Fig. 8 ("System response time over 50 trials") plots 50 values as vector markers. They are not
printed as numbers, so the "published" value of each is read off the plot: the marker's vertical
position on the PDF page (marker_y_pt, as stored in the PDF) converted to milliseconds with the
labelled y-axis ticks 380..460 (fig8_axes.csv). Page coordinates are stored to 0.001 pt, so a
published value is known to about +-0.001 ms (the tolerance used here, TOL_MS).

Recipe: np.random.seed(42); np.random.normal(423, 20, 114); trials 1-50 are draws 65-114.

Writes compare.csv (published, generated, diff = published - generated) and exits non-zero
unless every trial is reproduced within TOL_MS.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Int-J-Telemed-Appl-2025-PMC12483753-10.1155--ijta--8828363-response-time-plot"
TOL_MS = 0.001          # 1 microsecond-scale: page coordinates have 3 decimals

# --- the figure: marker positions and the y-axis calibration -------------------------------
markers = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
axes = list(csv.DictReader(open(HERE / "fig8_axes.csv", encoding="utf-8")))
ticks = [(float(r["value"]), float(r["page_pt"])) for r in axes if r["item"] == "y_tick"]
slope, intercept = np.polyfit([y for _, y in ticks], [v for v, _ in ticks], 1)
published = [slope * float(r["marker_y_pt"]) + intercept for r in markers]

# --- the generator: mean 423 ms, SD 20 ms ("423 +- 20 ms" in the paper) ----------------------
np.random.seed(42)
draws = np.random.normal(423, 20, 114)   # 114 draws; Fig. 8 shows draws 65-114
generated = draws[64:]                   # trials 1-50 (stream positions 64-113, zero-based)

# --- compare -------------------------------------------------------------------------------
rows, n_ok = [], 0
for r, p, g in zip(markers, published, generated):
    d = p - g
    ok = abs(d) <= TOL_MS
    n_ok += ok
    rows.append({"Trial number": r["Trial number"], "published": repr(float(p)), "generated": repr(float(g)),
                 "diff": "0" if d == 0 else f"{d:.2e}"})
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)

n = len(rows)
worst = max(abs(float(r["diff"])) for r in rows)
print(f"largest |published - generated| = {worst:.2e} ms (tolerance {TOL_MS} ms)")
print(f"\n{n_ok} of {n} plotted response times reproduced within {TOL_MS} ms.")
sys.exit(0 if n_ok == n and n == 50 else 1)
