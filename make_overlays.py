"""Overlay the generated values on Figure 8 of the article PDF.

Left: the figure as published. Right: the same figure with
  - every dot that replay.py reproduces circled in red,
  - the generated value (np.random.seed(42); np.random.normal(423, 20, ...)) drawn as a black
    cross at the dot's own x position and the y position of the generated value,
  - any extracted dot that is not reproduced circled in grey (there is none in this figure),
  - the reproduced series labelled with its stream positions and constants.

Writes overlays/figure_8_overlay.png. Needs PyMuPDF, NumPy and matplotlib, the article PDF in
sources/ and compare.csv (written by replay.py).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
NAME = "Int-J-Telemed-Appl-2025-PMC12483753-10.1155--ijta--8828363-response-time-plot"
PDF = HERE / "sources" / "10.1155--ijta--8828363.pdf"
PAGE = 10                 # page of the PDF that holds Fig. 8 (1-based)
TOL_MS = 0.001            # the tolerance of replay.py
OUT = HERE / "overlays"
ZOOM = 6                  # render scale (pixels per pt)
LABEL = "draws 65-114 (positions 64-113)\n423 + 20 z"
GENERATOR = "NumPy np.random.seed(42); normal(423, 20)"


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    cmp_ = {r["Trial number"]: r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    dots = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
    axes = list(csv.DictReader(open(HERE / "fig8_axes.csv", encoding="utf-8")))
    yt = [(float(r["value"]), float(r["page_pt"])) for r in axes if r["item"] == "y_tick"]
    xt = [float(r["page_pt"]) for r in axes if r["item"] == "x_tick"]
    a, b = np.polyfit([v for v, _ in yt], [y for _, y in yt], 1)       # y_pt = a * value + b

    rep, other = [], []
    for r in dots:
        c = cmp_.get(r["Trial number"])
        row = {"x": float(r["marker_x_pt"]), "y": float(r["marker_y_pt"])}
        if c is not None and abs(float(c["diff"])) <= TOL_MS:
            row["y_gen"] = a * float(c["generated"]) + b
            row["diff"] = abs(float(c["diff"]))
            rep.append(row)
        else:
            other.append(row)
    allp = rep + other

    # crop: the plot (axes, tick labels, titles, legend) around the extracted dots
    # (title above the top tick, y label at the left, x label and the "Mean" legend line below
    # the axis; the caption of Fig. 8 and the Fig. 7 caption above it stay outside)
    clip = fitz.Rect(min(xt) - 36, min(v for _, v in yt) - 35, max(xt) + 14, max(v for _, v in yt) + 58)
    doc = fitz.open(PDF)
    page = doc[PAGE - 1]
    clip &= page.rect
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    w_in = 7.0 * clip.width / clip.height + 0.4
    fig_, axs = plt.subplots(1, 2, figsize=(2 * w_in, 7.0), dpi=170)
    for ax in axs:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axs[0].set_title("Figure 8 as published", fontsize=11)
    axs[1].set_title(f"Figure 8: {len(rep)} of {len(allp)} dots reproduced by {GENERATOR}", fontsize=10)

    ax = axs[1]
    if other:
        ax.scatter([r["x"] for r in other], [r["y"] for r in other], s=60, facecolors="none",
                   edgecolors="0.45", linewidths=0.9)
    ax.scatter([r["x"] for r in rep], [r["y"] for r in rep], s=60, facecolors="none",
               edgecolors="#d62728", linewidths=1.0)
    ax.scatter([r["x"] for r in rep], [r["y_gen"] for r in rep], s=30, marker="+", color="black", linewidths=0.9)
    ax.annotate(LABEL, (clip.x1 - 3, clip.y1 - 2), ha="right", va="bottom", fontsize=7, color="#d62728",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d62728", lw=0.5, alpha=0.95))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (423 + 20 z)"),
    ]
    if other:
        handles.append(Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", label="published dot, not reproduced"))
    fig_.legend(handles=handles, loc="lower center", ncol=len(handles), fontsize=8.5, frameon=False)
    fig_.text(0.5, 0.045, f"max |published - generated| in this figure: {max(r['diff'] for r in rep):.4f} ms",
              ha="center", fontsize=8, color="0.3")
    fig_.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig_.savefig(OUT / "figure_8_overlay.png")
    plt.close(fig_)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
