# Global Food Price Inflation and Volatility Analysis

![Project Banner](screenshots/banner.webp)

![Project Type](https://img.shields.io/badge/Project_Type-Code--Based_Analytics-blue)
![Primary Language](https://img.shields.io/badge/Primary_Language-Python-blue)
![Analytics Tools](https://img.shields.io/badge/Analytics_Tools-SciPy_%7C_FastAPI-orange)
![Data Processing](https://img.shields.io/badge/Data_Processing-Pandas_%7C_NumPy_%7C_PyArrow-informational)
![Visualization Tools](https://img.shields.io/badge/Visualization_Tools-Recharts_%7C_Next.js-purple)
![Dashboard Platform](https://img.shields.io/badge/Dashboard_Platform-Next.js_%2B_FastAPI-red)
![Dataset Format](https://img.shields.io/badge/Dataset_Format-CSV_%2F_Parquet_%2F_JSON-green)
![Project Status](https://img.shields.io/badge/Project_Status-Completed-success)
![Project Year](https://img.shields.io/badge/Project_Year-2026-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Project Overview

This project investigates global food price inflation, annualized price volatility, currency-driven price transmission, and market channel dynamics across 96 countries and 4,629 markets from 2015 through 2026 using the World Food Programme (WFP) Global Food Prices Database. By processing 3,668,967 raw market observations into a 216,310-row homogeneous monthly country-commodity panel, the analysis separates domestic currency inflation from USD-denominated global price movements and evaluates price stability across five macroeconomic regimes. The final deliverables combine reproducible Python analytical scripts, non-parametric statistical tests, an interactive dark-mode web dashboard powered by FastAPI and Next.js, and an executive presentation deck.

## Business Understanding

Over the past decade, global food affordability has experienced overlapping shocks driven by the COVID-19 pandemic (2020–2021), geopolitical supply-chain and energy disruptions (2022–2023), and uneven post-peak macroeconomic adjustments (2024–2026). Relying solely on USD-denominated international indices or unadjusted cross-year averages obscures domestic purchasing-power erosion caused by local currency depreciation, changing country reporting coverage, and persistent monthly price swings even after annual inflation moderates.

- **Analytical Problem 1 — Currency Divergence:** Local currency food prices frequently diverge sharply from USD-equivalent prices when exchange rates depreciate, requiring dual-currency tracking across identical commodity series.
- **Analytical Problem 2 — Sticky Volatility:** Falling Year-over-Year (YoY) inflation in 2024–2026 does not guarantee restored household price stability if month-to-month annualized volatility remains elevated above pre-pandemic baselines.
- **Analytical Problem 3 — Structural Concentration & Channel Lag:** Risk profiles vary widely across 96 countries, 7 food categories, and `Retail` versus `Wholesale` channels, demanding segmented early-warning triggers.
- **Analytical Problem 4 — Partial 2026 Coverage Bias:** Because 2026 coverage is concentrated in Q1 (59 countries in January down to 45 in March, 13 in April, and 1 in May), raw 2026-vs-2025 comparisons must use exact matched-series Q1 pairs.
- **Core Business Objectives:** Quantify matched-series local vs. USD YoY trajectories, test volatility shifts across five time regimes, segment countries by inflation-volatility risk, measure Spearman associations with `Exchange rate` and `Fuel` drivers, and deliver an actionable monitoring dashboard.

## Dataset & Data Sources

The primary data originates from twelve annual CSV partitions of the World Food Programme (WFP) Global Food Prices Database spanning `2015-01-15` to `2026-05-15` (plus 3,030 anomalous `2026-12-15` records for `SYR`), totaling 3,668,967 records across 17 standardized columns (~487.4 MB raw). Downstream transformation produces cleaned row-level and aggregated panel Parquet artifacts alongside JSON analytical summaries in `dataset/`. Note that raw annual CSV files exceeding GitHub's file-size threshold (`2020`–`2025`) are excluded from version control via `.gitignore` while remaining reproducible from WFP releases.

| Dataset | Source | Period | Rows | Columns | Format |
|---|---|---|---:|---:|---|
| `wfp_food_prices_global_2015.csv` – `2026.csv` | World Food Programme (WFP) | 2015–2026 | 3,668,967 | 17 | CSV |
| `wfp_food_prices_cleaned.parquet` | `scripts/02_clean_and_transform.py` | 2015–2026 | 3,668,967 | 28 | Parquet |
| `wfp_series_monthly_panel.parquet` | `scripts/02_clean_and_transform.py` | 2015–2026 | 216,310 | 26 | Parquet |
| `analytics_summary.json` & `dashboard_data.json` | `scripts/03_eda_and_analysis.py` | 2015–2026 | 96 countries | Nested JSON | JSON |
| `profiling_report.json` & `cleaning_transformation_audit.json` | `scripts/01_data_profiling.py` / `02` | 2015–2026 | Audit metadata | Nested JSON | JSON |

## Tech Stack

| Category | Technology | Purpose |
|---|---|---|
| Programming Language | Python | End-to-end data profiling, cleaning, panel transformation, statistical testing, and API backend |
| Data Processing | Pandas, NumPy, PyArrow | Multi-file ingestion, Parquet serialization, regex unit standardization, and exact lag-12 self-joins |
| Statistical Analysis | SciPy | Kruskal-Wallis H-test, Mann-Whitney U-test, Spearman rank correlation, and winsorized Pearson checks |
| Validation & Testing | Python Assertions (`test_analytics.py`) | Automated unit checks for metric conversion and 100% row/country/category reconciliation |
| Backend API | FastAPI, Uvicorn, Pydantic | High-speed REST service (`/api/health`, `/api/dashboard`) for dynamic multi-filter KPI recalculation |
| Frontend Dashboard | Next.js, React, TypeScript, Tailwind CSS, Recharts | Interactive dark-mode analytical SPA with responsive charts, risk scatter plot, and sortable tables |
| Export & Presentation | Playwright-Core, MS Edge Headless, Canva | High-DPI full-page and 16:9 PNG dashboard exports plus 15-slide PPTX and PDF executive deck |

## Analytical Workflow

The project executes the standard ten-stage Data Analytics lifecycle, with each stage documented in `reports/` and backed by reproducible outputs in `scripts/` and `dataset/`.

| No. | Workflow | Status | Documentation |
|---:|---|---|---|
| 1 | Business Understanding | Mandatory (Completed) | [01. Business Understanding.md](reports/01.%20Business%20Understanding.md) |
| 2 | Data Understanding & Inspection | Mandatory (Completed) | [02. Data Understanding.md](reports/02.%20Data%20Understanding.md) |
| 3 | Data Profiling & Quality Assessment | Mandatory (Completed) | [03. Data Profiling & Quality Assessment.md](reports/03.%20Data%20Profiling%20%26%20Quality%20Assessment.md) |
| 4 | Data Cleaning | Conditional (Performed) | [04. Data Cleaning.md](reports/04.%20Data%20Cleaning.md) |
| 5 | Data Transformation & Preparation | Conditional (Performed) | [05. Data Transformation.md](reports/05.%20Data%20Transformation.md) |
| 6 | Exploratory Data Analysis (EDA) | Mandatory (Completed) | [06. Exploratory Data Analysis.md](reports/06.%20Exploratory%20Data%20Analysis.md) |
| 7 | Statistical Analysis | Conditional (Performed) | [07. Data Analysis.md](reports/07.%20Data%20Analysis.md) |
| 8 | Data Visualization | Mandatory (Completed) | [08. Data Visualization.md](reports/08.%20Data%20Visualization.md) |
| 9 | Insight Generation & Interpretation | Mandatory (Completed) | [09. Business Insights & Recommendations.md](reports/09.%20Business%20Insights%20%26%20Recommendations.md) |
| 10 | Reporting & Business Recommendation | Mandatory (Completed) | [10. Data Analysis Presentation.md](reports/10.%20Data%20Analysis%20Presentation.md) |

## Data Cleaning

Automated quality checks via `scripts/01_data_profiling.py` confirmed zero exact or composite-key duplicates, zero invalid dates, zero non-positive prices, and zero out-of-bounds coordinates across all 3,668,967 raw records. Rather than destructively dropping edge cases, `scripts/02_clean_and_transform.py` preserves 100% of rows while applying explicit boolean quality flags and text normalization.

| Issue Detected | Affected Rows | Cleaning Action | Outcome |
|---|---:|---|---|
| Leading/trailing whitespace in `commodity` | 4,555 | Applied `.str.strip()` across all 10 string columns | 0 whitespace anomalies; 0 new duplicates |
| Null `admin1`, `admin2`, `latitude`, `longitude` | 15,538 | Filled admin fields with `"National Average"`; set `is_national_aggregate = True` | Coordinates preserved as `NaN` without synthetic imputation |
| Missing `usdprice` (`SOM` and `MDA`) | 5,415 | Flagged `has_usdprice = False` and retained rows | Local-currency inflation calculations remain intact |
| Anomalous `2026-12-15` date (`SYR`) | 3,030 | Flagged `is_2026_dec_anomaly = True` | Isolated cleanly from 2026 monthly time-series panels |
| Mixed `non-food` records (`Fuel`, `Exchange rate`, wages) | 319,023 | Flagged `is_food = False` | Separated food inflation metrics from macro driver series |

1. Load and vertically concatenate all 12 schema-identical annual CSV files (`3,668,967` rows) without altering raw files.
2. Strip surrounding whitespace across categorical columns and validate composite uniqueness on `(countryiso3, date, market_id, commodity_id, pricetype, unit, priceflag, currency, price)`.
3. Parse `date` strictly with `%Y-%m-%d` and optimize integer and float column types (`int32`, `int16`, `int8`, `float64`).
4. Label national aggregates, flag missing `usdprice`, isolate `2026-12-15` records, and export `dataset/wfp_food_prices_cleaned.parquet`.

## Data Transformation & Preparation

To eliminate market-composition bias and package-size distortion, `scripts/02_clean_and_transform.py` standardizes metric units and aggregates raw market quotes into a homogeneous monthly panel (`dataset/wfp_series_monthly_panel.parquet`) of 216,310 observations, yielding 171,797 valid local YoY, 170,927 valid USD YoY, and 206,303 consecutive Month-over-Month (MoM) log-return records.

| Transformation Step | Scope / Coverage | Methodology | Output Variable / Artifact |
|---|---|---|---|
| Metric Unit Standardization | 3,167,762 of 3,349,944 food rows (94.56%) | Regex extraction for `KG`, `G`, `L`, `ML`, and `Pound` (`0.45359237 KG`); non-metric labeled `OTHER` | `unit_base_multiplier`, `unit_base_type`, `usdprice_per_std_unit` |
| Homogeneous Monthly Panel | Excludes `2026-12-15` anomaly | Median price aggregation per `(countryiso3, commodity_id, pricetype, unit, currency, year, month)` | `wfp_series_monthly_panel.parquet` (216,310 rows) |
| Exact Lag-12 & Lag-1 Joins | 171,797 YoY local; 206,303 MoM log-returns | Self-join on integer `ym_idx = year * 12 + month` (`t - 12` and `t - 1 == 1`) instead of blind `.shift()` | `yoy_local_pct`, `yoy_usd_pct`, `mom_log_ret_local`, `mom_log_ret_usd` |
| Regime & Risk Classification | 5 time regimes; 96 countries | Rule-based regime tagging and 4-quadrant country segmentation (`Median YoY`, `Peak`, `Annualized Volatility`) | `period_regime`, `risk_segment`, `chained_index_2016` |

1. Standardize metric quantities into `1 KG` or `1 L` equivalents via `standardize_unit()` while keeping non-convertible units (`Unit`, `Head`, `Packet`) separate.
2. Compute country-commodity-channel-unit-currency monthly medians across markets to suppress single-market noise.
3. Join each series strictly with its exact `t - 12` observation on `ym_idx` to prevent false YoY lags across reporting gaps.
4. Derive consecutive MoM log returns, annualized within-series volatility ($\text{SD}(\ln(P_t/P_{t-1})) \times \sqrt{12} \times 100$), and a chained global price index (`2016-01 = 100`).

## Statistical Analysis

Because hyperinflation episodes create severe right-skewness (`ZWE` peaking at `905.94%`, `SSD` at `396.72%`, `LBN` at `359.27%`), `scripts/03_eda_and_analysis.py` pairs non-parametric medians and interquartile ranges with formal distribution-free hypothesis tests and rank correlations.

| Analytical Test / Relationship | Sample / Scope | Statistic | p-value | Outcome |
|---|---|---:|---:|---|
| Kruskal-Wallis H-test (Local YoY across 5 Regimes) | 158,116 valid food series obs | $H = 6,082.52$ | $< 0.0001$ | Reject $H_0$; significant regime shift across 2015–2026 |
| Kruskal-Wallis H-test (USD YoY across 5 Regimes) | 157,264 valid USD series obs | $H = 3,259.34$ | $< 0.0001$ | Reject $H_0$; significant global USD cycle variation |
| Mann-Whitney U (Shock 2022–23 > Pre-Pandemic 2015–19) | 35,484 vs. 52,728 obs | $U = 1.21 \times 10^9$ | $< 0.0001$ | Confirm statistically higher inflation during 2022–2023 shock |
| Mann-Whitney U (Post-Peak 2024–25 < Shock 2022–23) | 34,594 vs. 35,484 obs | $U = 4.87 \times 10^8$ | $< 0.0001$ | Confirm significant nominal disinflation post-2023 |
| Mann-Whitney U (`Retail` vs. `Wholesale` Local YoY) | 130,603 vs. 27,513 obs | $U = 1.90 \times 10^9$ | $1.35 \times 10^{-46}$ | Confirm significant channel inflation & volatility gap |
| Spearman Rank (`Food Local YoY` vs. `Exchange Rate YoY`) | $n = 1,297$ country-months | $\rho = 0.7088$ | $1.60 \times 10^{-198}$ | Strong positive association (winsorized Pearson $r = 0.8737$) |
| Spearman Rank (`Food Local YoY` vs. `Fuel Local YoY`) | $n = 3,047$ country-months | $\rho = 0.4847$ | $2.53 \times 10^{-179}$ | Moderate-strong energy association (winsorized Pearson $r = 0.6872$) |

```python
# Excerpt from scripts/03_eda_and_analysis.py — Non-parametric regime & macro association tests
groups_yoy_loc = [
    yoy_food[yoy_food["period_regime"] == reg]["yoy_local_pct"].dropna().values
    for reg in REGIME_ORDER
]
kw_stat_loc, kw_p_loc = stats.kruskal(*groups_yoy_loc)

sp_r, sp_p = stats.spearmanr(sub["food_yoy_local"], sub["ex_rate_yoy"])
pe_r, pe_p = stats.pearsonr(sub["food_yoy_local"].clip(-50, 200), sub["ex_rate_yoy"].clip(-50, 200))
```

## Data Dictionary

Key raw schema attributes and engineered panel metrics used across the analytical pipeline and dashboard API:

| Field | Data Type | Description |
|---|---|---|
| `countryiso3` | `string` | Three-letter ISO country code covering 96 monitored nations |
| `date` | `datetime64[ns]` | Monthly price observation date (`YYYY-MM-DD`, typically the 15th of each month) |
| `market_id` / `market` | `int32` / `string` | Unique numeric market identifier (4,629 IDs) and market name |
| `category` | `string` | Commodity group (`7` food categories plus `non-food` for fuel, exchange rate, and wages) |
| `commodity_id` / `commodity` | `int32` / `string` | Unique commodity ID and whitespace-trimmed commodity name (872 total; 773 food) |
| `pricetype` | `string` | Market channel classification (`Retail` = 94.0%, `Wholesale` = 6.0%) |
| `unit` / `unit_base_type` | `string` | Original reporting unit (`170` unique values) and standardized base (`KG`, `L`, or `OTHER`) |
| `currency` | `string` | Local currency code (`83` distinct currencies across `96` countries) |
| `price` / `usdprice` | `float64` | Nominal local-currency price and WFP USD-converted reference price |
| `yoy_local_pct` / `yoy_usd_pct` | `float64` | Exact lag-12 Year-over-Year inflation rate (%) in local currency and USD |
| `mom_log_ret_local` / `usd` | `float64` | Consecutive 1-month log return used to calculate annualized volatility |
| `risk_segment` | `string` | Country tier (`Hyperinflation / Crisis`, `High Inflation & Volatility`, `Moderate Pressure`, `Relatively Stable`) |

## Data Pipeline & ETL

The analytical workflow separates immutable raw CSV ingestion from Parquet feature engineering, statistical aggregation, and REST API serving so that all downstream metrics remain deterministic and auditable via `scripts/test_analytics.py`.

```mermaid
flowchart LR
    A["12 Annual WFP CSVs (3.67M rows)"] --> B["01_data_profiling.py -> profiling_report.json"]
    A --> C["02_clean_and_transform.py"]
    C --> D["wfp_food_prices_cleaned.parquet"]
    C --> E["wfp_series_monthly_panel.parquet (216,310 rows)"]
    D & E --> F["03_eda_and_analysis.py"]
    F --> G["analytics_summary.json & dashboard_data.json"]
    G --> H["test_analytics.py (Reconciliation QA)"]
    G --> I["FastAPI /api/dashboard -> Next.js UI & PNG Exports"]
```

1. **Profile Raw Partitions:** `scripts/01_data_profiling.py` scans all 12 CSVs and emits `dataset/profiling_report.json`.
2. **Clean & Standardize:** `scripts/02_clean_and_transform.py` normalizes strings, flags anomalies, standardizes units, and writes cleaned and monthly panel Parquet files plus `dataset/cleaning_transformation_audit.json`.
3. **Analyze & Aggregate:** `scripts/03_eda_and_analysis.py` computes regime KPIs, Q1 matched pairs, correlations, hypothesis tests, and exports `dataset/analytics_summary.json` and `dataset/dashboard_data.json`.
4. **Verify & Serve:** `scripts/test_analytics.py` reconciles row and category totals before `dashboard/python/backend/main.py` serves filtered payloads to `DashboardApp.tsx`.

## Dashboard

The interactive executive dashboard provides policymakers, humanitarian analysts, and market monitoring teams with unified visibility into global food price inflation, currency-induced divergence, annualized volatility, and country-level risk tiers. Developed as a dark-mode Next.js application backed by a FastAPI analytical service, it translates the 216,310-row homogeneous panel into filterable decision views.

![Global Food Price Inflation and Volatility Dashboard](dashboard/exports/dashboard_full-page.png)

The full-page analytical layout pairs a persistent left navigation and scope-summary sidebar with a multi-row main canvas: top-level global filter controls and matched Q1 2026-vs-2025 benchmark cards sit above five headline KPI cards, followed by dual monthly trend and 5-regime composition charts, horizontal food category and top-10 commodity comparisons, a 96-country inflation-volatility risk quadrant scatter plot alongside macro correlation and `Retail`–`Wholesale` spread panels, a sortable country risk table, and evidence-backed strategic recommendations at the base.

**Key Performance Indicators (KPIs):**
- **Median YoY Inflation (Local Currency):** `5.26%` across all valid food series (`2016–2026`), peaking globally at `19.12%` in `2022-08`.
- **Median YoY Inflation (USD):** `1.68%` overall, peaking at `8.51%` in `2022-05`—three months before the local-currency peak.
- **Annualized Series Volatility (Local / USD):** `34.15%` median local volatility and `37.52%` median USD volatility across homogeneous series.
- **High-Inflation Prevalence (>10% YoY Local):** `41.16%` of all country-commodity-month observations exceeded `+10%` YoY inflation.
- **High-Risk & Crisis Countries:** `50 / 96` monitored nations classified in `Hyperinflation / Crisis` (`15`) or `High Inflation & Volatility` (`35`).
- **Matched Q1 2026 vs. Q1 2025 Benchmark:** Across `3,153` identical series-months in `58` countries, median local YoY slowed from `5.10%` to `1.97%`, whereas USD YoY accelerated from `0.89%` to `3.48%`.

**Interactive Features & Slicers:**
- **Global Multi-Dimensional Slicers:** Dynamic filtering by `Regime Period`, `Country Risk Segment`, `Food Category`, `ISO3 Country Code`, and free-text country/currency search with one-click reset.
- **Trend Mode Switcher:** Instant toggling on the monthly area chart between `Inflasi YoY (%)`, `Sebaran >10%`, and `Indeks Berantai` (`2016-01 = 100`).
- **Clickable Risk Quadrant & Country Drill-Down:** Interactive segment cards, hover tooltips displaying unclipped raw country metrics, sortable country columns, and row-click filtering with an expand-all (`96` countries) toggle.

**Deliverable & Live Access:**
- **Dashboard Backend Service:** [main.py](dashboard/python/backend/main.py)
- **Dashboard Frontend Component:** [DashboardApp.tsx](dashboard/python/frontend/src/components/DashboardApp.tsx)
- **Full-Page Dashboard Export:** [dashboard_full-page.png](dashboard/exports/dashboard_full-page.png)

## Data Visualizations

Analytical findings and executive storytelling are structured sequentially across 15 presentation visual slides (`Slide 01` through `Slide 15`) stored in `screenshots/`, moving from the live dashboard viewport to problem framing, methodology, empirical findings, and operational recommendations:

### Slide 01 — Interactive Executive Dashboard Viewport

![Slide 01 — Interactive Executive Dashboard Viewport](screenshots/Slide%2001.webp)

This viewport captures the primary dark-mode analytical console used to monitor global food inflation (`5.26%` local vs. `1.68%` USD), annualized volatility (`34.15%`), and high-inflation prevalence (`41.16%`) across `96` countries and `4,629` markets. By placing matched Q1 2026-vs-2025 benchmarks alongside global regime slicers and dual-currency monthly trajectories, analysts can immediately separate global USD supply shocks from localized currency pressures.

### Slide 02 — Executive Summary: Four Strategic Signals for 2026

![Slide 02 — Executive Summary: Four Strategic Signals for 2026](screenshots/Slide%2002.webp)

The executive summary synthesizes the investigation into four actionable decision pillars: moderating headline YoY inflation, persistent divergence between local and USD price dynamics, structurally sticky monthly volatility, and prioritized monitoring across risk tiers. Its central takeaway establishes that nominal disinflation in 2024–2026 does not eliminate affordability risk without multidimensional early-warning tracking.

### Slide 03 — Business Context & Analytical Problem Statement

![Slide 03 — Business Context & Analytical Problem Statement](screenshots/Slide%2003.webp)

This slide frames food security as an interaction between physical supply access and local purchasing power mediated by exchange rates, market structure, and subsidies. It highlights why single global price indices fail operationally and establishes the requirement to evaluate countries, currencies, food categories, time regimes, and `Retail`–`Wholesale` channels on consistent homogeneous series.

### Slide 04 — Business Objectives & Five Core Analytical Questions

![Slide 04 — Business Objectives & Five Core Analytical Questions](screenshots/Slide%2004.webp)

Five numbered diagnostic questions anchor the analytical scope, spanning geographic persistence of price pressure, the magnitude of the exchange-rate multiplier, crisis transmission lag duration, vulnerability across categories and channels, and quantitative intervention triggers. Structuring the inquiry around these five pillars ensures direct traceability from raw statistical tests to policy decisions.

### Slide 05 — Dataset Overview & Coverage Architecture

![Slide 05 — Dataset Overview & Coverage Architecture](screenshots/Slide%2005.webp)

Covering `2015–2026`, the WFP database encompasses `96` countries, `50` elevated-risk nations, `7` food categories, and `2` market channels (`Retail` and `Wholesale`) across `3,668,967` total records (`3,347,889` valid food records excluding the `2026-12` anomaly). The layered schema diagram illustrates how geographic hierarchies, commodity taxonomies, dual currencies, and monthly timestamps align inside the analytical panel.

### Slide 06 — Data Quality Audit & Preparation Pipeline

![Slide 06 — Data Quality Audit & Preparation Pipeline](screenshots/Slide%2006.webp)

A four-stage quality pipeline summarizes the data engineering safeguards executed prior to statistical modeling: completeness and uniqueness auditing (`0` duplicates), non-destructive flagging of missing `usdprice` (`5,415` rows) and national aggregates (`15,538` rows), isolation of partial 2026 coverage and the `2026-12-15` Syria anomaly (`3,030` rows), and regex standardization of `94.56%` of food rows into `KG`/`L` units.

### Slide 07 — Analytical Methodology & Statistical Framework

![Slide 07 — Analytical Methodology & Statistical Framework](screenshots/Slide%2007.webp)

The methodology flow details six sequential analytical controls designed for heavy-tailed inflation data: homogeneous series construction, exact lag-12 YoY and chained-index computation, non-parametric median/IQR summarization, annualized within-series log-return volatility, formal Kruskal-Wallis and Mann-Whitney U testing, and multi-source triangulation. Avoiding arithmetic means prevents hyperinflation outliers from distorting global benchmarks.

### Slide 08 — Overall Performance & Five Macroeconomic Time Regimes

![Slide 08 — Overall Performance & Five Macroeconomic Time Regimes](screenshots/Slide%2008.webp)

Tracking indexed local and USD price pressure across five historical regimes reveals a sharp systemic peak during `2022–2023` (`12.79%` median local YoY vs. `5.61%` USD), followed by partial normalization in `2024–2025` (`3.84%` local). The visual explicitly flags `2026*` as a partial-year regime (`Q1`-dominated) to prevent misinterpreting incomplete annual reporting as full-year stabilization.

### Slide 09 — Key Finding I: Exchange-Rate Multiplier & 3-Month Transmission Lag

![Slide 09 — Key Finding I: Exchange-Rate Multiplier & 3-Month Transmission Lag](screenshots/Slide%2009.webp)

This transmission diagram illustrates how global USD shocks propagate through local currency depreciation and import-cost pass-through before peaking in domestic retail markets roughly three months later (`2022-05` USD peak at `8.51%` versus `2022-08` local peak at `19.12%`). Supported by a Spearman rank correlation of $\rho = 0.71$ ($n = 1,297$), the finding proves that monitoring exchange rates provides an actionable lead-time advantage over lagging retail CPI reports.

### Slide 10 — Key Finding II: Nominal Disinflation vs. Sticky Structural Volatility

![Slide 10 — Key Finding II: Nominal Disinflation vs. Sticky Structural Volatility](screenshots/Slide%2010.webp)

Comparing indexed trajectories from `2022` through `Q1 2026` highlights a critical divergence: while headline YoY inflation declined steadily to `3.27%` in `2025` and `1.97%` in matched `Q1 2026`, annualized volatility (`28.62%` in `2024–2025` vs. `25.61%` pre-pandemic) and `Q1 2026` USD inflation (`3.48%` vs. `0.89%` in `Q1 2025`) remained structurally elevated. Low annual averages therefore mask ongoing month-to-month instability for vulnerable households.

### Slide 11 — Key Finding III: Country Risk Tiers, Category Disparity & Market Channels

![Slide 11 — Key Finding III: Country Risk Tiers, Category Disparity & Market Channels](screenshots/Slide%2011.webp)

Risk concentration across the dataset shows `50` countries in elevated-risk or hyperinflation tiers (`15` crisis nations including `SDN`, `SSD`, `ARG`, `SYR`, `IRN`, and `ZWE`), sharp disparity across the `7` food categories (`vegetables and fruits` at `83.90%` volatility versus `cereals and tubers` generating `37.26%` of all `>10%` inflation events), and a `+18.41%` median `Retail`–`Wholesale` spread where wholesale series exhibit higher volatility (`69.74%` vs. `53.09%`).

### Slide 12 — Business Insights & Strategic Policy Implications

![Slide 12 — Business Insights & Strategic Policy Implications](screenshots/Slide%2012.webp)

This synthesis maps empirical evidence directly into four operational domains: replacing single global thresholds with regime-calibrated food policy triggers, indexing cash-based social assistance in high-inflation currencies, hedging exchange-rate exposure ahead of retail pass-through, and tracking wholesale spreads as early friction indicators. It frames the transition from descriptive dashboards to proactive early-warning operations.

### Slide 13 — Business Recommendations & Phased Action Roadmap

![Slide 13 — Business Recommendations & Phased Action Roadmap](screenshots/Slide%2013.webp)

A four-horizon execution matrix translates priorities into concrete ownership and tracking KPIs across `0–30 days` (baseline and trigger setup), `31–90 days` (three-month lead-time early-warning pilot), `3–6 months` (cash transfer and staple market integration), and ongoing governance (regime review and false-alert auditing). Each horizon balances speed of deployment with measurable response lead time and targeting precision.

### Slide 14 — Conclusion & Immediate Next Steps

![Slide 14 — Conclusion & Immediate Next Steps](screenshots/Slide%2014.webp)

Closing on the core thesis—"Disinflation creates breathing room; volatility demands readiness"—this slide outlines three immediate mobilization steps: validating quantitative alert thresholds with policy owners, launching the exchange-rate plus 3-month lag signal pilot, and establishing cross-functional review cadences before upstream shocks reach retail consumers.

### Slide 15 — Appendix: Technical Guardrails & Methodology Reference

![Slide 15 — Appendix: Technical Guardrails & Methodology Reference](screenshots/Slide%2015.webp)

The appendix documents essential analytical guardrails for executive readers: exact KPI formulas (median YoY, IQR, annualized log-return volatility, matched spread), formal statistical tests executed, explicit data exclusions (`2026-12-15` Syria anomaly, missing `usdprice` handling, and partial 2026 matched-pair rules), and audit artifacts linking back to validated source tables.

## Key Findings & Insights

- **Local Currency Inflation More Than Doubled USD Inflation:** During the `2022–2023` shock regime, median local YoY inflation reached `12.79%` compared to `5.61%` in USD, with global monthly local inflation peaking at `19.12%` in `2022-08`—three months after the `2022-05` USD peak (`8.51%`).
- **Currency Depreciation Is the Strongest Macro Correlate:** Local food inflation correlates strongly with exchange-rate depreciation ($\rho = 0.7088$, $n = 1,297$), exceeding the association with domestic fuel prices ($\rho = 0.4847$, $n = 3,047$).
- **Disinflation Masks Persistent Price Volatility:** Although matched Q1 local inflation eased from `5.10%` (`Q1 2025`) to `1.97%` (`Q1 2026`), annualized series volatility in `2024–2025` remained at `28.62%` (above the `25.61%` pre-pandemic baseline) and `Q1 2026` USD inflation climbed to `3.48%`.
- **Half of Monitored Nations Face Elevated Risk:** `50 of 96` countries (`52.08%`) fall into `Hyperinflation / Crisis` (`15` countries, group median `19.37%` YoY) or `High Inflation & Volatility` (`35` countries, group median `41.03%` volatility).
- **Category & Market-Channel Asymmetry:** `vegetables and fruits` exhibit the highest volatility (`83.90%`) and median inflation (`6.25%`), whereas `cereals and tubers` drive `37.26%` of all `>10%` YoY occurrences globally. Across `4,354` matched pairs in `17` countries, `Retail` trades at a `+18.41%` median premium over `Wholesale`, while `Wholesale` fluctuates more sharply (`69.74%` vs. `53.09%` volatility).

| Finding | Evidence / Metric | Interpretation |
|---|---|---|
| Exchange-Rate Amplification | `12.79%` local vs. `5.61%` USD (2022–23); $\rho = 0.7088$ | Domestic currency weakness multiplies imported global food shocks |
| 3-Month Pass-Through Lag | USD peak `2022-05` (`8.51%`) $\rightarrow$ Local peak `2022-08` (`19.12%`) | Global USD and FX shifts provide a ~90-day early-warning window for retail prices |
| Sticky Post-Peak Volatility | `28.62%` (2024–25) vs. `25.61%` (2015–19); $H = 6,082.52$ ($p < 0.0001$) | Lower annual YoY averages still hide volatile monthly food budgets |
| Staple vs. Perishable Split | `cereals and tubers` `37.26%` of >10% events; `vegetables and fruits` `83.90%` vol | Stabilization requires staple supply buffers alongside cold-chain logistics |
| Wholesale Leading Volatility | `Wholesale` vol `69.74%` vs. `Retail` `53.09%`; `+18.41%` median spread | Upstream wholesale swings signal market stress before retail prices adjust |

## Reporting & Business Recommendations

While post-2023 disinflation has reduced headline global YoY food inflation toward `3.27%` (`2025`) and `1.97%` (matched `Q1 2026`), elevated structural volatility (`28.62%`), rising `Q1 2026` USD inflation (`3.48%`), and severe concentration in `50` high-risk nations require proactive, tiered interventions rather than passive monitoring.

1. **Deploy Exchange-Rate and Wholesale Early-Warning Triggers (High Priority):** Configure automated monthly alerts when `USD/LCU` depreciation exceeds `15%` YoY or `Wholesale` food inflation exceeds `10%` YoY across the `50` high-risk and crisis countries, capturing upstream shocks ahead of the ~3-month retail pass-through lag.
2. **Prioritize Cereal Stabilization & Index Cash Assistance (High Priority):** Focus grain reserve releases and import-smoothing policies on `cereals and tubers` (`37.26%` of all `>10%` inflation episodes) and dynamically index cash-based social transfers to local food baskets in the `15` hyperinflation countries (`SDN`, `SSD`, `ARG`, `SYR`, `IRN`, `ZWE`, `TUR`, `LBN`, `NGA`, `YEM`).
3. **Mitigate Perishable Volatility via Cold-Chain & Storage Investments (Medium Priority):** Target post-harvest storage and regional transport bottlenecks in `vegetables and fruits` (`83.90%` annualized volatility) and `pulses and nuts` (`56.09%`) to curb seasonal spikes.
4. **Restore 2026 Reporting Coverage & Audit FX Re-Pegs (Medium Priority):** Address the drop in country reporting coverage from `71` countries (`2025`) to `59` (`Jan 2026`) and `13` (`Apr 2026`), and isolate official USD exchange-rate re-pegs (such as `SYR` Jan 2026 and `IRN` May 2026) from real market price movements.

## Analysis Presentation

An executive 15-slide presentation summarizing the business problem, data quality guardrails, statistical methodology, empirical findings, and phased action roadmap is exported in both PowerPoint and PDF formats inside `presentation/`:

- **Executive Summary & Context:** Four 2026 decision signals, business problem framing, and five analytical questions.
- **Data Scope, Quality & Methodology:** Coverage of 3.67M records across 96 countries, non-destructive cleaning pipeline, and non-parametric statistical framework.
- **Empirical Evidence & Strategic Roadmap:** Five-regime performance, 3-month FX transmission lag, sticky volatility (`Q1 2026` vs. `Q1 2025`), 50-country risk segmentation, and 4-horizon recommendations.
- **PowerPoint Deck (`.pptx`):** [Global Food Price Analysis.pptx](presentation/Global%20Food%20Price%20Analysis.pptx)
- **PDF Deck (`.pdf`):** [Global Food Price Analysis.pdf](presentation/Global%20Food%20Price%20Analysis.pdf)

## Reproducibility & Execution

All analytical metrics, Parquet datasets, JSON summaries, automated reconciliation tests, and the interactive dashboard can be reproduced locally from the repository root (`scripts/` and `dashboard/python/`). Note that raw 2020–2025 CSV files (>50 MB) are excluded from Git via `.gitignore`; place the complete 12 WFP annual CSVs in `dataset/` to re-run stages `01` and `02` from scratch, or run `03_eda_and_analysis.py`, `test_analytics.py`, and the dashboard directly against the included Parquet and JSON artifacts.

1. **Install Python Analytical & API Dependencies:**
   ```bash
   pip install -r scripts/requirements.txt
   pip install fastapi uvicorn pydantic
   ```
2. **Execute the Analytical Pipeline & Reconciliation Tests:**
   ```bash
   python scripts/01_data_profiling.py
   python scripts/02_clean_and_transform.py
   python scripts/03_eda_and_analysis.py
   python scripts/test_analytics.py
   ```
3. **Launch the FastAPI Analytical Backend:**
   ```bash
   uvicorn main:app --app-dir dashboard/python/backend --host 127.0.0.1 --port 8000
   ```
4. **Launch the Next.js Interactive Dashboard Frontend:**
   ```bash
   cd dashboard/python/frontend
   npm install
   npm run dev
   ```

## Contributing

Contributions to extend regional coverage, refine unit conversion mappings, or add econometric modules are welcome through standard pull-request workflows:

1. Fork the repository.
2. Create a branch for the change.
3. Make the changes.
4. Validate or test the changes when applicable (`python scripts/test_analytics.py`).
5. Commit and push the branch.
6. Open a pull request with a clear explanation.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.

## Author & Contact

**Yohanes Dimas Pratama**

- GitHub: [github.com/weztcy](https://github.com/weztcy)
- Portfolio: [yohanesdimas.com](https://yohanesdimas.com)
- LinkedIn: [linkedin.com/in/yohanes-dimas](https://www.linkedin.com/in/yohanes-dimas)
