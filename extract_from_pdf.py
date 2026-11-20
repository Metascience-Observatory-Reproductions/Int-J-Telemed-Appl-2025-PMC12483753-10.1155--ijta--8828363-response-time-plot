"""Read the plotted points of Fig. 8 (and the bars of Fig. 9) out of the article PDF.

Optional step: the results are already committed (the Fig. 8 csv, fig8_axes.csv,
fig9_axes.csv, fig9_bars.csv), and replay.py / checks.py need only those files. Run this to see where they
come from. It needs PyMuPDF (`pip install pymupdf`) and the article PDF at
sources/10.1155--ijta--8828363.pdf (not redistributed; download it from the open-access
article). Page numbers below are the PDF's own (page 10 = journal page 10).
"""
import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
pdf = fitz.open(HERE / "sources" / "10.1155--ijta--8828363.pdf")
page = pdf[9]
drawings = page.get_drawings()

# Fig. 8: the 50 orange circular markers (fill colour 0.9647, 0.6314, 0.1176)
dots = [d for d in drawings if d["type"] == "fs" and d["fill"] and abs(d["fill"][0] - 0.9647) < 1e-3
        and abs(d["fill"][1] - 0.6314) < 1e-3]
dots.sort(key=lambda d: d["rect"].x0)
assert len(dots) == 50, len(dots)

# y-axis tick marks of Fig. 8: short horizontal strokes just left of the axis, labels 380..460
yticks = sorted(d["rect"].y0 for d in drawings
                if d["type"] == "fs" and 339 < d["rect"].x0 < 340 and d["rect"].height < 0.01 and 310 < d["rect"].y0 < 420)
assert len(yticks) == 5, yticks
yticks = yticks[::-1]          # 380 (lowest on the page, largest y) ... 460
# x-axis tick marks of Fig. 8, labels 0,10,...,50
xticks = sorted(d["rect"].x0 for d in drawings
                if d["rect"].width < 0.01 and 430 < d["rect"].y0 < 432 and 340 < d["rect"].x0 < 540)
assert len(xticks) == 6, xticks
# dashed "Mean = 423 ms" line
mean_line = [d for d in drawings if d["type"] == "s" and d["color"] and d["color"][0] > 0.8 and d["color"][1] < 0.5
             and d["rect"].height == 0 and d["rect"].width > 100]
assert len(mean_line) == 1
mean_y = mean_line[0]["rect"].y0

with open(HERE / "fig8_axes.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["item", "value", "page_pt"])
    for v, y in zip((380, 400, 420, 440, 460), yticks):
        w.writerow(["y_tick", v, repr(y)])
    for v, x in zip((0, 10, 20, 30, 40, 50), xticks):
        w.writerow(["x_tick", v, repr(x)])
    w.writerow(["mean_line_y", "", repr(mean_y)])

# Marker centre = middle of the circle's bounding box (y grows downwards on the page).
# The ms value is read off the y axis: straight-line fit through the five labelled ticks.
slope, icpt = np.polyfit(yticks, (380, 400, 420, 440, 460), 1)
with open(HERE / "Int-J-Telemed-Appl-2025-PMC12483753-10.1155--ijta--8828363-response-time-plot.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Trial number", "marker_x_pt", "marker_y_pt", "Response time (ms)"])
    for i, d in enumerate(dots, 1):
        r = d["rect"]
        y = (r.y0 + r.y1) / 2
        w.writerow([i, repr((r.x0 + r.x1) / 2), repr(y), repr(float(slope * y + icpt))])

# Fig. 9: five horizontal bars (teal), bottom to top: Sensor read, Filtering, Normalization,
# OLED output, HTTP upload; x-axis "Time (ms)" ticks 0,20,...,100 are 0.5 pt wide rectangles at y ~ 653
bars = [d for d in drawings if d["fill"] and abs(d["fill"][1] - 0.5019) < 1e-3 and abs(d["fill"][0]) < 0.02
        and len(d["items"]) == 1 and d["rect"].width > 20]
bars.sort(key=lambda d: -d["rect"].y0)
assert len(bars) == 5
names = ["Sensor read", "Filtering", "Normalization", "OLED output", "HTTP upload"]
xt9 = sorted((d["rect"].x0 + d["rect"].x1) / 2 for d in drawings
             if d["type"] == "f" and abs(d["rect"].width - 0.5) < 1e-3 and 652.9 < d["rect"].y0 < 653.1 and d["rect"].x0 > 360)
assert len(xt9) == 6, xt9
with open(HERE / "fig9_axes.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["item", "value", "page_pt"])
    for v, x in zip((0, 20, 40, 60, 80, 100), xt9):
        w.writerow(["x_tick", v, repr(x)])
with open(HERE / "fig9_bars.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["stage", "bar_x0_pt", "bar_x1_pt"])
    for n, d in zip(names, bars):
        w.writerow([n, repr(d["rect"].x0), repr(d["rect"].x1)])
print("wrote the Fig. 8 csv, fig8_axes.csv, fig9_bars.csv, fig9_axes.csv")
