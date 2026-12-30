# Hyytiälä SMEAR II · Atmospheric & Ecosystem Time-Series Analysis

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE) [![Language](https://img.shields.io/badge/language-Python-3776AB)](https://github.com/t17848384-cell/hyytiala-smear-analysis) [![Last commit](https://img.shields.io/github/last-commit/t17848384-cell/hyytiala-smear-analysis)](https://github.com/t17848384-cell/hyytiala-smear-analysis/commits) [![Website](https://img.shields.io/badge/website-yizhiqianxingzhe.me-38d6f5)](https://yizhiqianxingzhe.me)

![July 2020 daily mean PAR versus GPP, 31 days, Pearson r = 0.913. Axes start at zero.](docs/forest.svg)

[Open the notebook](smear_analysis.ipynb) · [Daily observations](results/q1_daily.csv) · [Regression results](results/q1_regression.csv)

图中每个点代表 2020 年 7 月的一天。横轴为日均光合有效辐射，纵轴为日均总初级生产力。

Time-series data cleaning, statistical modeling, and publication-quality visualization of 30-minute observational records from the **SMEAR II boreal forest station (Hyytiälä, Finland)**.

基于芬兰 **Hyytiälä SMEAR II** 寒温带森林观测站 30 分钟分辨率实测数据的时间序列清洗、统计回归与可视化分析项目。

---

## Research Questions / 分析主题

1. **Q1 · Summer Light & Carbon Uptake (2020-06 to 2020-08)**  
   How strongly does daily mean Photosynthetically Active Radiation (`PAR`) correlate with Gross Primary Production (`GPP`) across June, July, and August 2020?
2. **Q2 · Diurnal Winter Wind Profile (2020-12-21)**  
   How did hourly mean wind speed (`WS`) evolve across the 24 hourly intervals on the 2020 winter solstice?
3. **Q3 · Multi-Year Winter Solstice Wind Comparison (2020–2024)**  
   How does the hourly wind speed profile on 21 December vary across five consecutive years?

---

## Key Results / 核心发现

### 1. Summer 2020 Daily PAR vs. GPP

All 92 summer days had complete 48/48 paired half-hourly observations (4,416 paired records). Daily mean PAR and GPP exhibited strong positive linear relationships across all three months, peaking in July ($r = 0.913$, $R^2 = 0.834$):

| Month (2020) | Days | Pearson $r$ | $R^2$ | Slope | Intercept |
| --- | ---: | ---: | ---: | ---: | ---: |
| June | 30 | `0.747` | `0.558` | `0.00644` | `2.720` |
| **July** | **31** | **`0.913`** | **`0.834`** | `0.00963` | `3.009` |
| August | 31 | `0.900` | `0.809` | `0.01076` | `2.235` |

![Daily PAR and gross primary production at Hyytiälä, Summer 2020](results/q1_par_gpp.png)

### 2. Hourly Wind Speed on 21 December 2020

Wind speed peaked early at **5.12 m/s** (`02:00–03:00`), weakened through the morning with a mild midday recovery (`3.28 m/s` at `12:00–13:00`), reached a minimum of **1.44 m/s** (`22:00–23:00`), and averaged **2.86 m/s** across the day.

![Hourly wind speed on 21 December 2020](results/q2_wind_2020.png)

### 3. Multi-Year Comparison on 21 December (2020–2024)

Combining a stacked area overview with a shared-baseline multi-line chart highlights strong inter-annual synoptic variability—2023 recorded the highest daily mean (**3.59 m/s**) and 2022 the lowest (**2.16 m/s**, despite a late-evening surge to **5.14 m/s**):

| Year (Dec 21) | Mean (m/s) | Min Hourly (m/s) | Min Hour | Max Hourly (m/s) | Max Hour |
| --- | ---: | ---: | --- | ---: | --- |
| 2020 | `2.862` | `1.445` | `22:00` | `5.124` | `02:00` |
| 2021 | `3.517` | `2.907` | `09:00` | `4.322` | `22:00` |
| 2022 | `2.163` | `0.848` | `10:00` | `5.138` | `21:00` |
| **2023** | **`3.593`** | `0.673` | `02:00` | **`5.145`** | `13:00` |
| 2024 | `3.515` | `1.258` | `23:00` | `4.572` | `10:00` |

![Wind speed on 21 December, 2020–2024](results/q3_wind_comparison.png)

---

## Repository Structure / 目录结构

```text
hyytiala-smear-analysis/
├── smear_analysis.py       # Reproducible CLI script (data validation, CSV export & plotting)
├── smear_analysis.ipynb    # Annotated Jupyter Notebook with rendered outputs
├── requirements.txt        # Python dependencies (pandas, numpy, matplotlib)
├── data/
│   └── README.md           # SmartSMEAR dataset schema & download instructions
├── results/                # Precomputed CSV summaries & high-DPI figures
└── LICENSE                 # MIT License
```

---

## Quick Start / 快速运行

1. **Install dependencies**

   ```bash
   python -m pip install -r requirements.txt
   ```

2. **Prepare data**  
   Download `smeardata_flux.csv`, `smeardata_light.csv`, and `smeardata_meteo.txt` from [SmartSMEAR](https://smear.avaa.csc.fi/) into `data/` (see [data/README.md](data/README.md) for exact variable names).

3. **Run the script or notebook**

   ```bash
   python smear_analysis.py --data-dir ./data --out-dir ./results
   ```

   Or open `smear_analysis.ipynb` in Jupyter / VS Code and run all cells.

---

## Data Attribution & License

- **Code**: Released under the [MIT License](LICENSE).
- **Observational Data**: Sourced from the University of Helsinki **SMEAR II (Hyytiälä)** station via [SmartSMEAR](https://smear.avaa.csc.fi/) (CC BY 4.0). Raw observational CSV/TXT files are omitted from this repository; derived summary tables and figures are provided in `results/`.
