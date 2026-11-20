"""Consistency checks on Fig. 8 and Fig. 9 that need no knowledge of the generator, plus controls.

Reads only the committed csv files (see extract_from_pdf.py for where they come from).
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Int-J-Telemed-Appl-2025-PMC12483753-10.1155--ijta--8828363-response-time-plot"
rd = lambda f: list(csv.DictReader(open(HERE / f, encoding="utf-8")))

markers = rd(f"{NAME}.csv")
ax8 = rd("fig8_axes.csv")
ax9 = rd("fig9_axes.csv")
bars = rd("fig9_bars.csv")
trial = np.array([int(r["Trial number"]) for r in markers])
mx = np.array([float(r["marker_x_pt"]) for r in markers])
my = np.array([float(r["marker_y_pt"]) for r in markers])
ms_csv = np.array([float(r["Response time (ms)"]) for r in markers])

yt = np.array([[float(r["value"]), float(r["page_pt"])] for r in ax8 if r["item"] == "y_tick"])
xt = np.array([[float(r["value"]), float(r["page_pt"])] for r in ax8 if r["item"] == "x_tick"])
mean_y = float([r["page_pt"] for r in ax8 if r["item"] == "mean_line_y"][0])
sl, ic = np.polyfit(yt[:, 1], yt[:, 0], 1)
ms = sl * my + ic

print("1. Axis calibration of Fig. 8")
print(f"   y axis: {abs(1 / sl):.5f} pt per ms; largest tick residual of the straight-line fit = {np.abs(sl * yt[:, 1] + ic - yt[:, 0]).max():.5f} ms")
sx, ix = np.polyfit(xt[:, 1], xt[:, 0], 1)
print(f"   x axis: marker x positions equal trial numbers to within {np.abs(sx * mx + ix - trial).max():.5f} trials; trial numbers are 1..{trial.max()} in order: {bool((trial == np.arange(1, 51)).all())}")
print(f"   'Response time (ms)' column of the csv equals the recomputed value: {bool(np.allclose(ms, ms_csv, atol=1e-9))}")

print("2. Summary of the 50 plotted response times (ms)")
print(f"   mean {ms.mean():.3f}, SD (n-1) {ms.std(ddof=1):.3f}, min {ms.min():.3f}, max {ms.max():.3f}")
print(f"   dashed 'Mean = 423 ms' line is drawn at {sl * mean_y + ic:.4f} ms; the mean of the 50 plotted points is {ms.mean():.3f} ms")
print(f"   paper: 'average latency of 423 +- 20 ms'. Plotted points: mean {ms.mean():.2f} (rounds to {round(ms.mean())}), SD {ms.std(ddof=1):.2f} (rounds to {round(ms.std(ddof=1))})")
print(f"   values above 500 ms (the paper's 500-ms sampling cycle): {(ms > 500).sum()}")

print("3. Rounding pattern")
frac = np.abs(ms - np.round(ms))
print(f"   plotted values within 0.002 ms of a whole millisecond: {(frac < 0.002).sum()} of 50 (about 0.2 expected for unrounded values)")

print("4. Controls: the match is specific to seed 42 and stream position 64")
z42 = np.random.RandomState(42).standard_normal(200)
for off in (63, 64, 65):
    d = np.abs(423 + 20 * z42[off:off + 50] - ms)
    print(f"   seed 42, stream position {off}: largest |difference| = {d.max():.3f} ms")
best = []
v = (ms - ms.mean()) / ms.std()
for s in range(0, 500):
    z = np.random.RandomState(s).standard_normal(400)
    for o in range(0, 351):
        w = z[o:o + 50]
        r = np.dot(v, (w - w.mean()) / w.std()) / 50
        best.append((abs(r), s, o))
best.sort(reverse=True)
print(f"   correlation of the plotted values with every 50-draw window (offsets 0-350) of seeds 0-499 (175,500 windows):")
print(f"   highest |r| = {best[0][0]:.6f} (seed {best[0][1]}, position {best[0][2]}); next highest = {best[1][0]:.3f} (seed {best[1][1]}, position {best[1][2]})")
# chance of a single draw landing within 0.001 ms of a given target if the plotted value were an ordinary N(423, 20) value
p1 = 0.002 / (20 * np.sqrt(2 * np.pi))
print(f"   chance that one N(423, 20) value falls within 0.001 ms of a given number: at most {p1:.1e}")

print("5. Fig. 9 (latency breakdown): bar lengths read off the Time (ms) axis")
t9 = np.array([[float(r["value"]), float(r["page_pt"])] for r in ax9])
s9, i9 = np.polyfit(t9[:, 1], t9[:, 0], 1)
vals = []
for r in bars:
    val = s9 * float(r["bar_x1_pt"]) + i9
    vals.append(val)
    print(f"   {r['stage']:14s} {val:8.3f} ms")
print(f"   sum of the five bars = {sum(vals):.3f} ms; Fig. 8 mean line = {sl * mean_y + ic:.3f} ms")
