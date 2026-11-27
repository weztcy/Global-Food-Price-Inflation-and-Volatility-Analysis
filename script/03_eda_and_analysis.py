"""
Stage 6 & 7: Exploratory Data Analysis and Comprehensive Statistical Analysis
for Global Food Price Inflation and Volatility Analysis (2015-2026).

Reads:
- dataset/wfp_food_prices_cleaned.parquet
- dataset/wfp_series_monthly_panel.parquet

Outputs:
- dataset/analytics_summary.json  (full analytical tables, tests, EDA stats)
- dataset/dashboard_data.json     (validated compact payload for FastAPI dashboard)
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"

REGIME_ORDER = [
    "Pre-Pandemic (2015-2019)",
    "COVID-19 Shock (2020-2021)",
    "Global Food & Energy Shock (2022-2023)",
    "Post-Peak Adjustment (2024-2025)",
    "Partial Year (2026)",
]


def safe_float(val: object, digits: int = 2) -> float | None:
    if val is None or (isinstance(val, float) and (np.isnan(val) or np.isinf(val))):
        return None
    return round(float(val), digits)


def compute_annualized_vol(log_ret: pd.Series) -> float | None:
    s = log_ret.dropna()
    if len(s) < 3:
        return None
    return float(s.std(ddof=1) * np.sqrt(12.0) * 100.0)


def assign_risk_segment(med_yoy: float | None, ann_vol: float | None, peak_yoy: float | None) -> str:
    if med_yoy is None or ann_vol is None:
        return "Insufficient Data"
    if med_yoy >= 30.0 or (peak_yoy is not None and peak_yoy >= 100.0):
        return "Hyperinflation / Crisis"
    if med_yoy >= 10.0 or ann_vol >= 35.0:
        return "High Inflation & Volatility"
    if med_yoy >= 5.0 or ann_vol >= 20.0:
        return "Moderate Pressure"
    return "Relatively Stable"


def main() -> None:
    panel = pd.read_parquet(DATASET_DIR / "wfp_series_monthly_panel.parquet")
    cleaned = pd.read_parquet(
        DATASET_DIR / "wfp_food_prices_cleaned.parquet",
        columns=[
            "countryiso3", "date", "year", "month", "year_month",
            "market_id", "market", "latitude", "longitude",
            "category", "commodity", "commodity_id", "unit",
            "priceflag", "pricetype", "currency", "price", "usdprice",
            "usdprice_per_std_unit", "unit_base_type",
            "is_food", "is_national_aggregate", "is_2026_dec_anomaly", "period_regime",
        ],
    )

    # Filter out 2026-12 SYR anomaly for time-series consistency
    cleaned_valid = cleaned[~cleaned["is_2026_dec_anomaly"]].copy()
    food_panel = panel[panel["is_food"]].copy()
    nonfood_panel = panel[~panel["is_food"]].copy()

    # 1. Global KPIs
    yoy_food = food_panel.dropna(subset=["yoy_local_pct"]).copy()
    yoy_usd_food = food_panel.dropna(subset=["yoy_usd_pct"]).copy()
    mom_food = food_panel.dropna(subset=["mom_log_ret_local"]).copy()

    # Monthly global food inflation & volatility series (require >= 20 countries for global representativeness;
    # Apr-May 2026 have <=13 countries and are analyzed separately as partial coverage)
    monthly_counts = yoy_food.groupby("year_month")["countryiso3"].nunique()
    valid_yms = monthly_counts[monthly_counts >= 20].index
    yoy_monthly_src = yoy_food[yoy_food["year_month"].isin(valid_yms)]

    monthly_trend = []
    for ym, grp in yoy_monthly_src.groupby("year_month", sort=True):
        usd_g = grp["yoy_usd_pct"].dropna()
        loc_g = grp["yoy_local_pct"].dropna()
        mom_g = mom_food[mom_food["year_month"] == ym]["mom_log_ret_local"].dropna()
        ann_vol_cs = float(mom_g.std(ddof=1) * np.sqrt(12.0) * 100.0) if len(mom_g) >= 10 else None
        monthly_trend.append({
            "year_month": ym,
            "year": int(grp["year"].iloc[0]),
            "month": int(grp["month"].iloc[0]),
            "countries": int(grp["countryiso3"].nunique()),
            "series_count": int(len(grp)),
            "median_yoy_local": safe_float(loc_g.median()),
            "p25_yoy_local": safe_float(loc_g.quantile(0.25)),
            "p75_yoy_local": safe_float(loc_g.quantile(0.75)),
            "p90_yoy_local": safe_float(loc_g.quantile(0.90)),
            "mean_yoy_local_trimmed": safe_float(loc_g.clip(-50, 200).mean()),
            "median_yoy_usd": safe_float(usd_g.median()) if len(usd_g) else None,
            "p25_yoy_usd": safe_float(usd_g.quantile(0.25)) if len(usd_g) else None,
            "p75_yoy_usd": safe_float(usd_g.quantile(0.75)) if len(usd_g) else None,
            "pct_above_10_local": safe_float((loc_g > 10.0).mean() * 100.0),
            "pct_above_25_local": safe_float((loc_g > 25.0).mean() * 100.0),
            "pct_above_10_usd": safe_float((usd_g > 10.0).mean() * 100.0) if len(usd_g) else None,
            "cross_sec_vol_ann": safe_float(ann_vol_cs),
        })

    # Chained global median food price index (2016-01 = 100) using consecutive MoM median log return
    mom_valid = mom_food[mom_food["year"] >= 2016].copy()
    mom_med_by_ym = (
        mom_valid.groupby("year_month")["mom_log_ret_local"]
        .agg(["median", "count"])
        .reset_index()
        .sort_values("year_month")
    )
    mom_med_by_ym = mom_med_by_ym[mom_med_by_ym["count"] >= 20]
    idx_val = 100.0
    idx_map = {}
    for i, row in mom_med_by_ym.iterrows():
        if row["year_month"] == "2016-01":
            idx_val = 100.0
        else:
            idx_val = idx_val * float(np.exp(row["median"]))
        idx_map[row["year_month"]] = round(idx_val, 2)

    for m_row in monthly_trend:
        m_row["chained_index_2016"] = idx_map.get(m_row["year_month"])

    # Peak global median YoY inflation month
    peak_month_row = max(monthly_trend, key=lambda r: r["median_yoy_local"] or -999)
    peak_usd_month_row = max(monthly_trend, key=lambda r: r["median_yoy_usd"] or -999)

    # 2. Annual & Regime Comparison
    yearly_food_stats = []
    for yr, grp in yoy_food.groupby("year", sort=True):
        mom_yr_df = mom_food[mom_food["year"] == yr]
        mom_yr = mom_yr_df["mom_log_ret_local"].dropna()
        mom_usd_yr = mom_yr_df["mom_log_ret_usd"].dropna()
        ser_vol_loc = mom_yr_df.groupby(["countryiso3", "commodity_id", "pricetype", "unit"])["mom_log_ret_local"].apply(compute_annualized_vol).dropna()
        ser_vol_usd = mom_yr_df.groupby(["countryiso3", "commodity_id", "pricetype", "unit"])["mom_log_ret_usd"].apply(compute_annualized_vol).dropna()
        usd_g = grp["yoy_usd_pct"].dropna()
        yearly_food_stats.append({
            "year": int(yr),
            "countries": int(grp["countryiso3"].nunique()),
            "series_obs": int(len(grp)),
            "median_yoy_local": safe_float(grp["yoy_local_pct"].median()),
            "iqr_yoy_local": safe_float(grp["yoy_local_pct"].quantile(0.75) - grp["yoy_local_pct"].quantile(0.25)),
            "median_yoy_usd": safe_float(usd_g.median()) if len(usd_g) else None,
            "pct_above_10_local": safe_float((grp["yoy_local_pct"] > 10.0).mean() * 100.0),
            "pct_above_25_local": safe_float((grp["yoy_local_pct"] > 25.0).mean() * 100.0),
            "ann_vol_local": safe_float(ser_vol_loc.median()) if len(ser_vol_loc) else safe_float(compute_annualized_vol(mom_yr)),
            "ann_vol_usd": safe_float(ser_vol_usd.median()) if len(ser_vol_usd) else safe_float(compute_annualized_vol(mom_usd_yr)),
            "pooled_vol_local": safe_float(compute_annualized_vol(mom_yr)),
            "pooled_vol_usd": safe_float(compute_annualized_vol(mom_usd_yr)),
        })

    # Period-matched Q1 2026 vs Q1 2025 comparison (Jan-Mar exact country-commodity-pricetype-unit pairs)
    q1_2025 = yoy_food[(yoy_food["year"] == 2025) & (yoy_food["month"].isin([1, 2, 3]))][
        ["countryiso3", "commodity_id", "pricetype", "unit", "month", "yoy_local_pct", "yoy_usd_pct"]
    ].rename(columns={"yoy_local_pct": "yoy_loc_2025", "yoy_usd_pct": "yoy_usd_2025"})
    q1_2026 = yoy_food[(yoy_food["year"] == 2026) & (yoy_food["month"].isin([1, 2, 3]))][
        ["countryiso3", "commodity_id", "pricetype", "unit", "month", "yoy_local_pct", "yoy_usd_pct"]
    ].rename(columns={"yoy_local_pct": "yoy_loc_2026", "yoy_usd_pct": "yoy_usd_2026"})
    q1_matched = q1_2025.merge(
        q1_2026, on=["countryiso3", "commodity_id", "pricetype", "unit", "month"], how="inner"
    )
    q1_matched_summary = {
        "matched_series_months": int(len(q1_matched)),
        "matched_countries": int(q1_matched["countryiso3"].nunique()),
        "q1_2025_median_yoy_local": safe_float(q1_matched["yoy_loc_2025"].median()),
        "q1_2026_median_yoy_local": safe_float(q1_matched["yoy_loc_2026"].median()),
        "q1_2025_median_yoy_usd": safe_float(q1_matched["yoy_usd_2025"].median()),
        "q1_2026_median_yoy_usd": safe_float(q1_matched["yoy_usd_2026"].median()),
        "q1_2025_pct_above_10": safe_float((q1_matched["yoy_loc_2025"] > 10.0).mean() * 100.0),
        "q1_2026_pct_above_10": safe_float((q1_matched["yoy_loc_2026"] > 10.0).mean() * 100.0),
    }

    regime_stats = []
    for reg in REGIME_ORDER:
        grp = yoy_food[yoy_food["period_regime"] == reg]
        mom_reg = mom_food[mom_food["period_regime"] == reg]
        ser_vol_loc = mom_reg.groupby(["countryiso3", "commodity_id", "pricetype", "unit"])["mom_log_ret_local"].apply(compute_annualized_vol).dropna()
        ser_vol_usd = mom_reg.groupby(["countryiso3", "commodity_id", "pricetype", "unit"])["mom_log_ret_usd"].apply(compute_annualized_vol).dropna()
        usd_g = grp["yoy_usd_pct"].dropna()
        regime_stats.append({
            "regime": reg,
            "countries": int(grp["countryiso3"].nunique()),
            "series_obs": int(len(grp)),
            "median_yoy_local": safe_float(grp["yoy_local_pct"].median()),
            "p25_yoy_local": safe_float(grp["yoy_local_pct"].quantile(0.25)),
            "p75_yoy_local": safe_float(grp["yoy_local_pct"].quantile(0.75)),
            "median_yoy_usd": safe_float(usd_g.median()) if len(usd_g) else None,
            "pct_above_10_local": safe_float((grp["yoy_local_pct"] > 10.0).mean() * 100.0),
            "ann_vol_local": safe_float(ser_vol_loc.median()) if len(ser_vol_loc) else safe_float(compute_annualized_vol(mom_reg["mom_log_ret_local"])),
            "ann_vol_usd": safe_float(ser_vol_usd.median()) if len(ser_vol_usd) else safe_float(compute_annualized_vol(mom_reg["mom_log_ret_usd"])),
        })

    # 3. Category & Contribution Analysis
    total_high_infl_obs = int((yoy_food["yoy_local_pct"] > 10.0).sum())
    category_stats = []
    for cat, grp in yoy_food.groupby("category", sort=False):
        mom_c = mom_food[mom_food["category"] == cat]
        usd_g = grp["yoy_usd_pct"].dropna()
        high_cnt = int((grp["yoy_local_pct"] > 10.0).sum())
        category_stats.append({
            "category": cat,
            "countries": int(grp["countryiso3"].nunique()),
            "commodities": int(grp["commodity_id"].nunique()),
            "series_obs": int(len(grp)),
            "median_yoy_local": safe_float(grp["yoy_local_pct"].median()),
            "p25_yoy_local": safe_float(grp["yoy_local_pct"].quantile(0.25)),
            "p75_yoy_local": safe_float(grp["yoy_local_pct"].quantile(0.75)),
            "median_yoy_usd": safe_float(usd_g.median()) if len(usd_g) else None,
            "pct_above_10_local": safe_float((grp["yoy_local_pct"] > 10.0).mean() * 100.0),
            "share_of_high_infl_obs": safe_float(high_cnt / total_high_infl_obs * 100.0) if total_high_infl_obs else 0.0,
            "ann_vol_local": safe_float(compute_annualized_vol(mom_c["mom_log_ret_local"])),
            "ann_vol_usd": safe_float(compute_annualized_vol(mom_c["mom_log_ret_usd"])),
        })
    category_stats.sort(key=lambda x: x["median_yoy_local"] or 0, reverse=True)

    # Category x Year matrix
    cat_year = []
    for (cat, yr), grp in yoy_food.groupby(["category", "year"], sort=True):
        cat_year.append({
            "category": cat,
            "year": int(yr),
            "median_yoy_local": safe_float(grp["yoy_local_pct"].median()),
            "median_yoy_usd": safe_float(grp["yoy_usd_pct"].dropna().median()) if grp["yoy_usd_pct"].notna().any() else None,
            "pct_above_10": safe_float((grp["yoy_local_pct"] > 10.0).mean() * 100.0),
        })

    # 4. Non-food (Fuel & Exchange Rate) and Correlation Analysis
    # Identify Exchange rate and Fuel series per country-month
    ex_rate = nonfood_panel[nonfood_panel["commodity"].str.contains("Exchange rate", case=False, na=False)]
    fuel = nonfood_panel[nonfood_panel["commodity"].str.contains("Fuel", case=False, na=False)]

    ex_cm = (
        ex_rate.groupby(["countryiso3", "year_month"], as_index=False)
        .agg(ex_rate_yoy=("yoy_local_pct", "median"))
    )
    fuel_cm = (
        fuel.groupby(["countryiso3", "year_month"], as_index=False)
        .agg(fuel_yoy_local=("yoy_local_pct", "median"), fuel_yoy_usd=("yoy_usd_pct", "median"))
    )
    food_cm = (
        yoy_food.groupby(["countryiso3", "year", "year_month", "period_regime"], as_index=False)
        .agg(
            food_yoy_local=("yoy_local_pct", "median"),
            food_yoy_usd=("yoy_usd_pct", "median"),
            series_n=("yoy_local_pct", "size"),
        )
    )

    macro_cm = food_cm.merge(ex_cm, on=["countryiso3", "year_month"], how="left").merge(
        fuel_cm, on=["countryiso3", "year_month"], how="left"
    )

    # Correlations
    corr_results = {}
    pairs = [
        ("food_local_vs_exchange_rate", "food_yoy_local", "ex_rate_yoy"),
        ("food_local_vs_fuel_local", "food_yoy_local", "fuel_yoy_local"),
        ("food_usd_vs_fuel_usd", "food_yoy_usd", "fuel_yoy_usd"),
        ("food_local_vs_food_usd", "food_yoy_local", "food_yoy_usd"),
    ]
    for name, c1, c2 in pairs:
        sub = macro_cm[[c1, c2]].dropna()
        if len(sub) >= 20:
            sp_r, sp_p = stats.spearmanr(sub[c1], sub[c2])
            # Trimmed/clipped Pearson on [-50, 200] to avoid hyperinflation leverage bias
            s1 = sub[c1].clip(-50, 200)
            s2 = sub[c2].clip(-50, 200)
            pe_r, pe_p = stats.pearsonr(s1, s2)
            corr_results[name] = {
                "n": int(len(sub)),
                "spearman_r": safe_float(sp_r, 4),
                "spearman_p": float(sp_p),
                "pearson_winsorized_r": safe_float(pe_r, 4),
                "pearson_winsorized_p": float(pe_p),
            }

    # 5. Country Ranking, Volatility & Risk Segmentation
    # Also get country coordinates & raw obs count
    geo_country = (
        cleaned_valid.groupby("countryiso3", as_index=False)
        .agg(
            raw_obs=("price", "size"),
            food_obs=("is_food", "sum"),
            markets=("market_id", "nunique"),
            commodities=("commodity_id", "nunique"),
            currency=("currency", lambda s: s.mode().iloc[0] if len(s) else None),
            lat=("latitude", "median"),
            lon=("longitude", "median"),
            min_year=("year", "min"),
            max_year=("year", "max"),
        )
    )

    country_stats = []
    for c_iso, g_geo in geo_country.set_index("countryiso3").iterrows():
        c_yoy = yoy_food[yoy_food["countryiso3"] == c_iso]
        c_mom = mom_food[mom_food["countryiso3"] == c_iso]
        c_ex = ex_cm[ex_cm["countryiso3"] == c_iso]["ex_rate_yoy"].dropna()

        # Within-series median volatility across commodity series (avoids mixing commodities in std)
        series_vols = c_mom.groupby(["commodity_id", "pricetype", "unit"])["mom_log_ret_local"].apply(compute_annualized_vol).dropna()
        series_vols_usd = c_mom.groupby(["commodity_id", "pricetype", "unit"])["mom_log_ret_usd"].apply(compute_annualized_vol).dropna()

        med_yoy_loc = float(c_yoy["yoy_local_pct"].median()) if len(c_yoy) >= 12 else None
        p75_yoy_loc = float(c_yoy["yoy_local_pct"].quantile(0.75)) if len(c_yoy) >= 12 else None
        peak_yoy_loc = float(c_yoy.groupby("year_month")["yoy_local_pct"].median().max()) if len(c_yoy) >= 12 else None
        med_yoy_usd = float(c_yoy["yoy_usd_pct"].dropna().median()) if c_yoy["yoy_usd_pct"].notna().sum() >= 12 else None
        ann_vol_loc = float(series_vols.median()) if len(series_vols) > 0 else None
        ann_vol_usd = float(series_vols_usd.median()) if len(series_vols_usd) > 0 else None
        pct_gt10 = float((c_yoy["yoy_local_pct"] > 10.0).mean() * 100.0) if len(c_yoy) >= 12 else None

        latest_yr = int(c_yoy["year"].max()) if len(c_yoy) else None
        latest_yoy_loc = float(c_yoy[c_yoy["year"] == latest_yr]["yoy_local_pct"].median()) if latest_yr else None

        # Pre-2020 vs 2022-2023 vs 2024-2025
        yoy_pre = c_yoy[c_yoy["year"] <= 2019]["yoy_local_pct"]
        yoy_shock = c_yoy[c_yoy["year"].isin([2022, 2023])]["yoy_local_pct"]
        yoy_post = c_yoy[c_yoy["year"].isin([2024, 2025])]["yoy_local_pct"]

        seg = assign_risk_segment(med_yoy_loc, ann_vol_loc, peak_yoy_loc)
        country_stats.append({
            "countryiso3": c_iso,
            "currency": g_geo["currency"],
            "raw_obs": int(g_geo["raw_obs"]),
            "food_obs": int(g_geo["food_obs"]),
            "yoy_obs": int(len(c_yoy)),
            "markets": int(g_geo["markets"]),
            "commodities": int(g_geo["commodities"]),
            "min_year": int(g_geo["min_year"]),
            "max_year": int(g_geo["max_year"]),
            "lat": safe_float(g_geo["lat"], 4),
            "lon": safe_float(g_geo["lon"], 4),
            "median_yoy_local": safe_float(med_yoy_loc),
            "p75_yoy_local": safe_float(p75_yoy_loc),
            "peak_monthly_median_yoy": safe_float(peak_yoy_loc),
            "median_yoy_usd": safe_float(med_yoy_usd),
            "ann_vol_local": safe_float(ann_vol_loc),
            "ann_vol_usd": safe_float(ann_vol_usd),
            "pct_above_10_local": safe_float(pct_gt10),
            "ex_rate_median_yoy": safe_float(c_ex.median()) if len(c_ex) >= 6 else None,
            "latest_yoy_year": latest_yr,
            "latest_yoy_local": safe_float(latest_yoy_loc),
            "pre2020_yoy_local": safe_float(yoy_pre.median()) if len(yoy_pre) >= 6 else None,
            "shock22_23_yoy_local": safe_float(yoy_shock.median()) if len(yoy_shock) >= 6 else None,
            "post24_25_yoy_local": safe_float(yoy_post.median()) if len(yoy_post) >= 6 else None,
            "risk_segment": seg,
        })

    country_stats.sort(key=lambda x: (x["median_yoy_local"] is not None, x["median_yoy_local"] or -999), reverse=True)

    # Risk segment distribution
    seg_summary = []
    cs_df = pd.DataFrame(country_stats)
    for seg_name, grp in cs_df.groupby("risk_segment"):
        seg_summary.append({
            "segment": seg_name,
            "country_count": int(len(grp)),
            "median_yoy_local": safe_float(grp["median_yoy_local"].median()) if grp["median_yoy_local"].notna().any() else None,
            "median_ann_vol_local": safe_float(grp["ann_vol_local"].median()) if grp["ann_vol_local"].notna().any() else None,
            "median_yoy_usd": safe_float(grp["median_yoy_usd"].median()) if grp["median_yoy_usd"].notna().any() else None,
        })

    # Country x Year summary for interactive dashboard filtering
    cy_df = (
        yoy_food.groupby(["countryiso3", "year"], as_index=False)
        .agg(
            median_yoy_local=("yoy_local_pct", "median"),
            median_yoy_usd=("yoy_usd_pct", "median"),
            pct_above_10=("yoy_local_pct", lambda s: (s > 10.0).mean() * 100.0),
            series_obs=("yoy_local_pct", "size"),
        )
    )
    cy_vol_series = (
        mom_food.groupby(["countryiso3", "year", "commodity_id", "pricetype", "unit"], as_index=False)
        .agg(ser_vol=("mom_log_ret_local", compute_annualized_vol))
    )
    cy_vol = (
        cy_vol_series.groupby(["countryiso3", "year"], as_index=False)
        .agg(ann_vol_local=("ser_vol", "median"))
    )
    cy_merged = cy_df.merge(cy_vol, on=["countryiso3", "year"], how="left")
    country_year_list = [
        {
            "countryiso3": r["countryiso3"],
            "year": int(r["year"]),
            "median_yoy_local": safe_float(r["median_yoy_local"]),
            "median_yoy_usd": safe_float(r["median_yoy_usd"]),
            "pct_above_10": safe_float(r["pct_above_10"]),
            "ann_vol_local": safe_float(r["ann_vol_local"]),
            "series_obs": int(r["series_obs"]),
        }
        for _, r in cy_merged.iterrows()
    ]

    # 6. Top 20 Food Commodities (by country & series coverage)
    comm_stats = []
    for comm, grp in yoy_food.groupby("commodity"):
        n_countries = int(grp["countryiso3"].nunique())
        if len(grp) < 200 or n_countries < 5:
            continue
        mom_c = mom_food[mom_food["commodity"] == comm]
        usd_std = grp["median_usd_std"].dropna()
        comm_stats.append({
            "commodity": comm,
            "category": grp["category"].mode().iloc[0],
            "countries": n_countries,
            "series_obs": int(len(grp)),
            "median_yoy_local": safe_float(grp["yoy_local_pct"].median()),
            "median_yoy_usd": safe_float(grp["yoy_usd_pct"].dropna().median()) if grp["yoy_usd_pct"].notna().any() else None,
            "pct_above_10": safe_float((grp["yoy_local_pct"] > 10.0).mean() * 100.0),
            "ann_vol_local": safe_float(compute_annualized_vol(mom_c["mom_log_ret_local"])),
            "median_usd_per_std_unit": safe_float(usd_std.median(), 3) if len(usd_std) else None,
        })
    comm_stats.sort(key=lambda x: x["series_obs"], reverse=True)
    top_commodities = comm_stats[:25]

    # 7. Retail vs Wholesale & Priceflag comparison
    pt_stats = []
    for pt, grp in yoy_food.groupby("pricetype"):
        mom_pt = mom_food[mom_food["pricetype"] == pt]
        pt_stats.append({
            "pricetype": pt,
            "countries": int(grp["countryiso3"].nunique()),
            "series_obs": int(len(grp)),
            "median_yoy_local": safe_float(grp["yoy_local_pct"].median()),
            "p75_yoy_local": safe_float(grp["yoy_local_pct"].quantile(0.75)),
            "median_yoy_usd": safe_float(grp["yoy_usd_pct"].dropna().median()),
            "ann_vol_local": safe_float(compute_annualized_vol(mom_pt["mom_log_ret_local"])),
        })

    # Matched Retail-Wholesale Spread (same country, commodity, year_month, unit)
    ret_sub = food_panel[food_panel["pricetype"] == "Retail"][
        ["countryiso3", "commodity_id", "commodity", "category", "unit", "year_month", "year", "median_price", "median_usdprice", "yoy_local_pct"]
    ].rename(columns={"median_price": "retail_price", "median_usdprice": "retail_usd", "yoy_local_pct": "retail_yoy"})
    whs_sub = food_panel[food_panel["pricetype"] == "Wholesale"][
        ["countryiso3", "commodity_id", "unit", "year_month", "median_price", "median_usdprice", "yoy_local_pct"]
    ].rename(columns={"median_price": "wholesale_price", "median_usdprice": "wholesale_usd", "yoy_local_pct": "wholesale_yoy"})
    rw_matched = ret_sub.merge(whs_sub, on=["countryiso3", "commodity_id", "unit", "year_month"], how="inner")
    rw_matched = rw_matched[(rw_matched["wholesale_price"] > 0) & (rw_matched["retail_price"] > 0)]
    rw_matched["rw_spread_pct"] = (rw_matched["retail_price"] / rw_matched["wholesale_price"] - 1.0) * 100.0
    # Filter absurd unit mismatches where spread is < -80% or > 500%
    rw_clean = rw_matched[(rw_matched["rw_spread_pct"] > -50) & (rw_matched["rw_spread_pct"] < 300)]

    rw_summary = {
        "matched_pairs": int(len(rw_clean)),
        "matched_countries": int(rw_clean["countryiso3"].nunique()),
        "median_retail_wholesale_spread_pct": safe_float(rw_clean["rw_spread_pct"].median()),
        "p25_spread_pct": safe_float(rw_clean["rw_spread_pct"].quantile(0.25)),
        "p75_spread_pct": safe_float(rw_clean["rw_spread_pct"].quantile(0.75)),
        "retail_yoy_median": safe_float(rw_clean["retail_yoy"].dropna().median()),
        "wholesale_yoy_median": safe_float(rw_clean["wholesale_yoy"].dropna().median()),
    }

    # Priceflag breakdown in raw cleaned food data
    pf_stats = []
    for pf, grp in cleaned_valid[cleaned_valid["is_food"]].groupby("priceflag"):
        pf_stats.append({
            "priceflag": pf,
            "rows": int(len(grp)),
            "pct_rows": safe_float(len(grp) / int(cleaned_valid["is_food"].sum()) * 100.0),
            "countries": int(grp["countryiso3"].nunique()),
            "median_usdprice": safe_float(grp["usdprice"].dropna().median()),
        })

    # 8. Statistical Hypothesis Tests
    groups_yoy_loc = [
        yoy_food[yoy_food["period_regime"] == reg]["yoy_local_pct"].dropna().values
        for reg in REGIME_ORDER
    ]
    kw_stat_loc, kw_p_loc = stats.kruskal(*groups_yoy_loc)

    groups_yoy_usd = [
        yoy_food[yoy_food["period_regime"] == reg]["yoy_usd_pct"].dropna().values
        for reg in REGIME_ORDER
    ]
    kw_stat_usd, kw_p_usd = stats.kruskal(*groups_yoy_usd)

    pre_loc = yoy_food[yoy_food["period_regime"] == "Pre-Pandemic (2015-2019)"]["yoy_local_pct"].dropna()
    shock_loc = yoy_food[yoy_food["period_regime"] == "Global Food & Energy Shock (2022-2023)"]["yoy_local_pct"].dropna()
    post_loc = yoy_food[yoy_food["period_regime"] == "Post-Peak Adjustment (2024-2025)"]["yoy_local_pct"].dropna()

    mw_shock_vs_pre_u, mw_shock_vs_pre_p = stats.mannwhitneyu(shock_loc, pre_loc, alternative="greater")
    mw_post_vs_shock_u, mw_post_vs_shock_p = stats.mannwhitneyu(post_loc, shock_loc, alternative="less")

    ret_yoy_arr = yoy_food[yoy_food["pricetype"] == "Retail"]["yoy_local_pct"].dropna()
    whs_yoy_arr = yoy_food[yoy_food["pricetype"] == "Wholesale"]["yoy_local_pct"].dropna()
    mw_rw_u, mw_rw_p = stats.mannwhitneyu(ret_yoy_arr, whs_yoy_arr, alternative="two-sided")

    stat_tests = {
        "kruskal_yoy_local_across_regimes": {"h_stat": safe_float(kw_stat_loc, 2), "p_value": float(kw_p_loc)},
        "kruskal_yoy_usd_across_regimes": {"h_stat": safe_float(kw_stat_usd, 2), "p_value": float(kw_p_usd)},
        "mannwhitney_shock_gt_pre_local": {"u_stat": safe_float(mw_shock_vs_pre_u, 1), "p_value": float(mw_shock_vs_pre_p)},
        "mannwhitney_post_lt_shock_local": {"u_stat": safe_float(mw_post_vs_shock_u, 1), "p_value": float(mw_post_vs_shock_p)},
        "mannwhitney_retail_vs_wholesale_yoy": {"u_stat": safe_float(mw_rw_u, 1), "p_value": float(mw_rw_p)},
    }

    # Global median series-level annualized volatility
    global_ser_vol_loc = mom_food.groupby(["countryiso3", "commodity_id", "pricetype", "unit"])["mom_log_ret_local"].apply(compute_annualized_vol).dropna()
    global_ser_vol_usd = mom_food.groupby(["countryiso3", "commodity_id", "pricetype", "unit"])["mom_log_ret_usd"].apply(compute_annualized_vol).dropna()

    # Global headline KPIs
    overall_kpis = {
        "total_raw_rows": int(len(cleaned)),
        "total_valid_rows_excl_2026_12": int(len(cleaned_valid)),
        "total_food_rows": int(cleaned_valid["is_food"].sum()),
        "total_countries": int(cleaned_valid["countryiso3"].nunique()),
        "countries_with_yoy": int(yoy_food["countryiso3"].nunique()),
        "total_markets": int(cleaned_valid["market_id"].nunique()),
        "total_food_commodities": int(cleaned_valid[cleaned_valid["is_food"]]["commodity_id"].nunique()),
        "date_min": str(cleaned_valid["date"].min().date()),
        "date_max_valid": str(cleaned_valid["date"].max().date()),
        "global_median_yoy_local": safe_float(yoy_food["yoy_local_pct"].median()),
        "global_median_yoy_usd": safe_float(yoy_usd_food["yoy_usd_pct"].median()),
        "global_pct_above_10_local": safe_float((yoy_food["yoy_local_pct"] > 10.0).mean() * 100.0),
        "global_ann_vol_local": safe_float(global_ser_vol_loc.median()),
        "global_ann_vol_usd": safe_float(global_ser_vol_usd.median()),
        "peak_local_inflation_month": peak_month_row["year_month"],
        "peak_local_inflation_median_yoy": peak_month_row["median_yoy_local"],
        "peak_usd_inflation_month": peak_usd_month_row["year_month"],
        "peak_usd_inflation_median_yoy": peak_usd_month_row["median_yoy_usd"],
        "latest_full_year_2025_median_yoy_local": next((r["median_yoy_local"] for r in yearly_food_stats if r["year"] == 2025), None),
        "latest_full_year_2025_median_yoy_usd": next((r["median_yoy_usd"] for r in yearly_food_stats if r["year"] == 2025), None),
        "q1_2026_matched_yoy_local": q1_matched_summary["q1_2026_median_yoy_local"],
        "q1_2026_matched_yoy_usd": q1_matched_summary["q1_2026_median_yoy_usd"],
        "high_or_crisis_countries": int(sum(1 for c in country_stats if c["risk_segment"] in ("Hyperinflation / Crisis", "High Inflation & Volatility"))),
    }

    summary = {
        "overall_kpis": overall_kpis,
        "q1_matched_2025_vs_2026": q1_matched_summary,
        "yearly_food_stats": yearly_food_stats,
        "regime_stats": regime_stats,
        "monthly_trend": monthly_trend,
        "category_stats": category_stats,
        "category_year": cat_year,
        "country_stats": country_stats,
        "risk_segments": seg_summary,
        "top_commodities": top_commodities,
        "pricetype_stats": pt_stats,
        "retail_wholesale_matched": rw_summary,
        "priceflag_stats": pf_stats,
        "macro_correlations": corr_results,
        "statistical_tests": stat_tests,
    }

    with open(DATASET_DIR / "analytics_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    dashboard_payload = {
        **summary,
        "country_year": country_year_list,
    }
    with open(DATASET_DIR / "dashboard_data.json", "w", encoding="utf-8") as fh:
        json.dump(dashboard_payload, fh)

    print("EDA & Analysis complete!")
    print(json.dumps({
        "overall_kpis": overall_kpis,
        "q1_matched": q1_matched_summary,
        "regime_stats": regime_stats,
        "macro_correlations": corr_results,
        "statistical_tests": stat_tests,
        "risk_segments": seg_summary,
    }, indent=2))


if __name__ == "__main__":
    main()
