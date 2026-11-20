# Reproducing data in "Kalman-Normalized GSR Analysis for Real-Time Stress Quantification in Wearable Systems" with a random number generator

**Summary**

- All 50 plotted points of Fig. 8 ("System response time over 50 trials", response time in ms) equal the output of NumPy's legacy generator: `np.random.seed(42)`, then `np.random.normal(423, 20, ...)`, trials 1-50 being draws 65-114. 50 of 50 points agree within 0.001 ms, the resolution of the figure's vector coordinates.
- The mean (423) and SD (20) of the recipe are the "423 ± 20 ms" the paper reports for its response time. The paper presents Fig. 8 as 50 measured trials: "Figure 8 measures over 50 real-time trials during participant tests". It does not say the values were generated.
- The dashed "Mean = 423 ms" line is drawn at 423.000 ms. The mean of the 50 plotted points is 423.78 ms and their SD is 19.41 ms, so the reported "423 ± 20" equals the generator's parameters rather than the plotted sample's own summary.
- The five stage bars of Fig. 9 (latency breakdown) read 50, 80, 70, 110 and 113 ms, which sum to 423 ms.

## Paper

K. Swetha, K. V. D. Kiran. "Kalman-Normalized GSR Analysis for Real-Time Stress Quantification in Wearable Systems". *International Journal of Telemedicine and Applications*, 2025, article 8828363. DOI: [10.1155/ijta/8828363](https://doi.org/10.1155/ijta/8828363). Europe PMC: [PMC12483753](https://europepmc.org/article/PMC/PMC12483753).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Figure

The values are the 50 orange markers of Fig. 8 (page 10 of the PDF; caption "Figure 8: System response time", plot title "System response time over 50 trials", axes "Trial number" and "Response time (ms)"). They are vector markers and are not printed as numbers; each marker's value is read from its position on the page against the labelled y-axis ticks 380-460 (`extract_from_pdf.py`, results in `Int-J-Telemed-Appl-2025-PMC12483753-10.1155--ijta--8828363-response-time-plot.csv` and `fig8_axes.csv`).

What the paper says about them:

- 6.4.3 Response Time Distribution: "Figure 8 measures over 50 real-time trials during participant tests; this graph visualizes the response time (sensor read to OLED/cloud output)." and "The average latency of 423 ± 20 ms affirms that our system provides reliable subsecond stress feedback during all test sessions."
- 5.3 Response Time and System Latency: "Through repeated timed trials across 50 cycles, the average response time (from sensor input to OLED + cloud update) was measured as 423 ± 20 ms".
- Data availability: Data Availability Statement: "The data that support the findings of this study are available from the corresponding author upon reasonable request." The article does not mention simulation, random draws or a seed in connection with Fig. 8.

## Finding

```python
import numpy as np

np.random.seed(42)
draws = np.random.normal(423, 20, 114)   # mean 423 ms, SD 20 ms
response_time_ms = draws[64:]            # trials 1-50 are draws 65-114
print(response_time_ms.round(3))
```

- Distribution: normal, mean 423, SD 20 (the "423 ± 20 ms" of the text). Values are used unrounded: the plotted positions agree with the unrounded draws.
- Stream position: the 50 plotted points are draws 65-114 of the seed-42 stream. The 64 draws before them do not appear in Fig. 8 (see "Not explained").
- No derived columns. The paper does not say the values were simulated.
- Run `python replay.py`; it prints `50 of 50 plotted response times reproduced within 0.001 ms.` and writes `compare.csv`.

## Published vs generated values

Fig. 8 (ms). Complete list in `compare.csv`.

<table>
<tr><th>Trial number</th><th>published (ms, read off Fig. 8)</th><th>generated (ms)</th><th>diff (ms)</th></tr>
<tr><td>1</td><td>439.251</td><td>439.251</td><td>3.07e-04</td></tr>
<tr><td>2</td><td>450.125</td><td>450.125</td><td>2.76e-04</td></tr>
<tr><td>3</td><td>421.560</td><td>421.560</td><td>-1.03e-04</td></tr>
<tr><td>4</td><td>443.071</td><td>443.071</td><td>1.96e-04</td></tr>
<tr><td>5</td><td>430.233</td><td>430.233</td><td>4.53e-04</td></tr>
<tr><td colspan="4">trials 6-45: see compare.csv</td></tr>
<tr><td>46</td><td>421.511</td><td>421.511</td><td>3.11e-04</td></tr>
<tr><td>47</td><td>384.625</td><td>384.625</td><td>2.24e-04</td></tr>
<tr><td>48</td><td>422.470</td><td>422.470</td><td>4.74e-04</td></tr>
<tr><td>49</td><td>424.205</td><td>424.205</td><td>1.33e-04</td></tr>
<tr><td>50</td><td>472.265</td><td>472.265</td><td>4.12e-04</td></tr>
</table>

## Figure overlays

Red rings mark published dots that `replay.py` reproduces, black `+` marks the generated value at the dot's own trial number, and a grey ring would mark an extracted dot that is not reproduced (none in this figure).

![Figure 8: 50 of 50 points reproduced](overlays/figure_8_overlay.png)

Figure 8 of Swetha et al. 2025 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. The axis calibration is clean: the five labelled y ticks fit a straight line to within 0.00026 ms, and the marker x positions equal the trial numbers 1-50 to within 0.00017 trials.
2. The plotted points have mean 423.779, SD 19.409, minimum 370.605 and maximum 472.265 ms. The dashed mean line is at 423.0000 ms. The text reports "423 ± 20 ms"; the sample's own mean rounds to 424 and its SD to 19.
3. The plotted values are not rounded: none of the 50 lies within 0.002 ms of a whole millisecond (about 0.2 expected by chance).
4. Controls. Shifting the stream by one draw in either direction (positions 63 or 65) leaves a largest difference of 83.688 ms. Correlating the plotted values with every 50-draw window (offsets 0-350) of seeds 0-499, 175,500 windows, gives |r| = 1.000000 for seed 42 at position 64 and at most 0.593 for any other.
5. Fig. 9 bars read 49.999, 80.000, 69.999, 109.999 and 112.999 ms (Sensor read, Filtering, Normalization, OLED output, HTTP upload), sum 422.996 ms, i.e. 423 within the reading precision. The paper describes Fig. 9 as "the contribution of each internal processing stage (sampling, filtering, display, and cloud) toward the total system delay".
6. A single N(423, 20) value would fall within 0.001 ms of a given number with probability at most 4.0e-05.

## Not explained

- The 64 draws before the plotted block (stream positions 0-63) are not identified. No other part of the paper was found to use them; Fig. 4 (32 individuals, four stress levels) was only roughly compared with the seed-42 stream, with no match seen, and that comparison is not part of this repository.
- Table 2 (16 persons, integer GSR readings, transcribed in `screen/table2_transcribed.csv`): not shown to come from any generator, but the test was incomplete. A CPU run of `rngdetect screen --deep` over its 16 columns (13-14 values each) found no hit before it stopped at its 600 s time limit (`screen/table2_screen.json`, `"error": "timeout after 600s"`). Columns this short give weak evidence either way.
- How the values entered the figure is not established. The figure's mean line and the text's "423 ± 20" equal the generator's parameters. Possible explanations include placeholder or illustrative values left in a plot, or a generated latency series used in place of the logged one; the repository cannot distinguish these.
- Only the plotted y values were reproduced; the colours, line and marker styles are not data.

## Open checks

- Obtain the raw timing log from the authors ("available from the corresponding author upon reasonable request") and compare it with the figure.
- Check Fig. 4a/4b, Fig. 5 and Table 2 against other generators, seeds and transformations (this review tested only the seed-42 stream by correlation, and a timed-out screen for Table 2).
- Check whether the authors' code (not published with the paper) draws 64 values from a first plot before Fig. 8.

## Technical notes

- NumPy's legacy `RandomState` Gaussian generator produces normals in pairs (polar method). Draws 0-63 are 32 whole pairs, so the 50 plotted values start on a pair boundary ("even" alignment); `np.random.normal(423, 20, 50)` called after 64 earlier Gaussian draws gives the same values as slicing `[64:]` from one call of 114.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12483753.1/PMC12483753.1.pdf [page 10], y 'p10-fam1' | `np.random.seed(42)`, then `363.0048962020202 + -23.591480503497863 * np.random.standard_normal(114)` | — | 64–113 | 0 of 50 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Int-J-Telemed-Appl-2025-PMC12483753-10.1155--ijta--8828363-response-time-plot.csv` | the 50 Fig. 8 markers: trial number, page position (pt), value in ms read off the axis |
| `fig8_axes.csv`, `fig9_axes.csv`, `fig9_bars.csv` | axis tick positions, the mean line, and the Fig. 9 bar ends, as stored in the PDF |
| `extract_from_pdf.py` | optional: re-extracts the csv files from the article PDF (needs PyMuPDF and the PDF in `sources/`) |
| `replay.py` | regenerates the values with NumPy only and compares them; writes `compare.csv` |
| `compare.csv` | published, generated, diff for each trial |
| `checks.py` | the supporting observations above |
| `make_overlays.py`, `overlays/` | draws the reproduced dots and generated values on Fig. 8 (needs PyMuPDF, matplotlib and the PDF in `sources/`); writes `overlays/figure_8_overlay.png` |
| `screen/` | transcription of Table 2 and the (timed-out) screen output for it |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "No funding was received for this manuscript."
