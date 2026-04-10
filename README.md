# Subband Dashboard — NB Timing Tests

An interactive Python dashboard for evaluating the Gaussianity of pulsar timing residuals across frequency subbands. Built with [Panel](https://panel.holoviz.org/) and [HvPlot](https://hvplot.holoviz.org/).

![Dashboard Screenshot](Screenshot_of_dashboard.png)

---

## Overview

This tool helps determine the optimal number of subbands for narrowband (NB) pulsar timing by:

- Visualizing normalized profiles for each subband (by **area** and **peak** normalization methods)
- Computing and displaying profile differences between methods
- Running three statistical Gaussianity tests on each subband's residuals
- Rendering binary pass/fail heatmaps across all subbands

---

## Features

| Panel | Description |
|---|---|
| **Normalization by Area / Peak** | Swipeable comparison of area- vs. peak-normalized profiles per subband |
| **Normalization Difference** | Swipeable comparison of area and peak profile differences |
| **Gaussianity Tests** | Per-subband table with AD, Shapiro-Wilk, and D'Agostino test statistics and p-values. Cells with p < 0.05 are highlighted red |
| **AD p-value Heatmaps** | Green/red heatmap showing which subbands pass/fail the Anderson-Darling test, for both area and peak difference methods |

---

## Requirements

### Conda Environment

Create the environment from the provided YAML file:

```bash
conda env create -f dashboard_env.yml
conda activate dashboard
```

Key dependencies include:

- Python 3.9
- `panel` 1.3.6
- `hvplot` 0.9.1
- `holoviews` 1.18.1
- `pandas` 2.2.0
- `numpy` 1.26.3
- `scipy` 1.11.4
- `statsmodels`
- `matplotlib`
- `natsort`

---

## Input Data Structure

The dashboard expects data organized in the following directory structure:

```
threshold_<threshold>/
└── nchan_<nchan>/
    └── Files/
        ├── Norm_area_method/
        │   ├── Norm_*.csv       # Normalized profiles (area method)
        │   └── Profile_*.csv    # Profile differences (area method)
        └── Norm_peak_method/
            ├── Norm_*.csv       # Normalized profiles (peak method)
            └── Profile_*.csv    # Profile differences (peak method)
```

Each `.csv` file should contain a single column of numerical residual values for a given subband.

---

## Usage

Run the dashboard from the command line, passing the threshold and number of channels as arguments:

```bash
python dashboard_updated_2026.py <threshold> <nchan>
```

**Example:**

```bash
python dashboard_updated_2026.py 5 64
```

The dashboard will open in your browser automatically. Use the **Subband** selector in the sidebar to browse through individual subbands and inspect their profiles and statistics.

### Exiting

Click **Exit** to terminate the server process, then click **Close Tab** to close the browser tab.

---

## Statistical Tests

For each subband, three normality tests are applied to the four datasets (Norm Area, Norm Peak, Area Difference, Peak Difference):

| Test | Null Hypothesis |
|---|---|
| Anderson-Darling (AD) | Data is drawn from a normal distribution |
| Shapiro-Wilk | Data is drawn from a normal distribution |
| D'Agostino K² | Data is drawn from a normal distribution |

A p-value below **0.05** indicates the data is likely **non-Gaussian** (highlighted in red in the table).

---

## File Structure

```
subband_dashboard/
├── dashboard_updated_2026.py   # Main dashboard script
├── dashboard_env.yml           # Conda environment specification
└── README.md                   # This file
```

---

## Notes

- The dashboard is designed to be run locally; `template.show()` launches a local server.
- Column names in the DataFrames are zero-padded integers (e.g., `005`, `012`) for correct natural sorting.
- The heatmaps are computed once at startup and are not reactive to the subband slider.
