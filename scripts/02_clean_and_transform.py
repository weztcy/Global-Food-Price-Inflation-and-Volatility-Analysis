"""
Stage 4 & 5: Data Cleaning and Transformation
for WFP Global Food Prices Database (2015-2026).

Preserves all 12 raw CSV files in dataset/ untouched.
Outputs:
- dataset/wfp_food_prices_cleaned.parquet
- dataset/wfp_series_monthly_panel.parquet
- dataset/cleaning_transformation_audit.json
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"

UNIT_PATTERN = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(KG|G|L|ML)\s*$", re.IGNORECASE)


def standardize_unit(unit_series: pd.Series) -> tuple[pd.Series, pd.Series]:
    """
    Map standard metric weight/volume units to base KG or L multiplier.
    Returns (multiplier_to_base, base_unit_type) where base_unit_type is 'KG', 'L', or 'OTHER'.
    """
    unique_units = unit_series.dropna().unique()
    mult_map: dict[str, float] = {}
    type_map: dict[str, str] = {}

    for u in unique_units:
        u_clean = str(u).strip()
        u_upper = u_clean.upper()
        if u_upper == "KG":
            mult_map[u] = 1.0
            type_map[u] = "KG"
        elif u_upper == "G":
            mult_map[u] = 0.001
            type_map[u] = "KG"
        elif u_upper == "L":
            mult_map[u] = 1.0
            type_map[u] = "L"
        elif u_upper == "ML":
            mult_map[u] = 0.001
            type_map[u] = "L"
        elif u_upper == "POUND":
            mult_map[u] = 0.45359237
            type_map[u] = "KG"
        else:
            m = UNIT_PATTERN.match(u_clean)
            if m:
                qty = float(m.group(1))
                u_t = m.group(2).upper()
                if u_t == "KG":
                    mult_map[u] = qty
                    type_map[u] = "KG"
                elif u_t == "G":
                    mult_map[u] = qty / 1000.0
                    type_map[u] = "KG"
                elif u_t == "L":
                    mult_map[u] = qty
                    type_map[u] = "L"
                elif u_t == "ML":
                    mult_map[u] = qty / 1000.0
                    type_map[u] = "L"
            else:
                mult_map[u] = np.nan
                type_map[u] = "OTHER"

    return unit_series.map(mult_map), unit_series.map(type_map)


def main() -> None:
    files = sorted(DATASET_DIR.glob("wfp_food_prices_global_*.csv"))
    if not files:
        raise FileNotFoundError(f"No raw WFP CSVs found in {DATASET_DIR}")

    dfs = [pd.read_csv(f, low_memory=False) for f in files]
    df = pd.concat(dfs, ignore_index=True)
    raw_rows = int(len(df))

    # 1. String whitespace standardization
    str_cols = [
        "countryiso3", "admin1", "admin2", "market", "category",
        "commodity", "unit", "priceflag", "pricetype", "currency",
    ]
    trimmed_counts = {}
    for c in str_cols:
        non_null = df[c].notna()
        before = df.loc[non_null, c].astype(str)
        after = before.str.strip()
        trimmed_counts[c] = int((before != after).sum())
        df.loc[non_null, c] = after

    # 2. Temporal parsing & calendar features
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="raise")
    df["year"] = df["date"].dt.year.astype("int16")
    df["month"] = df["date"].dt.month.astype("int8")
    df["quarter"] = df["date"].dt.quarter.astype("int8")
    df["year_month"] = df["date"].dt.to_period("M").astype(str)

    # 3. Missing value flags & handling (no blind deletion)
    df["is_national_aggregate"] = df["admin1"].isna()
    national_agg_rows = int(df["is_national_aggregate"].sum())
    df["admin1"] = df["admin1"].fillna("National Average")
    df["admin2"] = df["admin2"].fillna("National Average")

    df["has_usdprice"] = df["usdprice"].notna()
    missing_usd_rows = int((~df["has_usdprice"]).sum())

    # 4. Domain & coverage flags
    df["is_food"] = df["category"] != "non-food"
    df["is_2026_dec_anomaly"] = (df["year"] == 2026) & (df["month"] == 12)
    dec_2026_rows = int(df["is_2026_dec_anomaly"].sum())

    # 5. Exact duplicate verification after trimming
    exact_dups_after_trim = int(df.duplicated(subset=[
        "countryiso3", "date", "market_id", "commodity_id",
        "pricetype", "unit", "priceflag", "currency", "price"
    ]).sum())
    if exact_dups_after_trim > 0:
        df = df.drop_duplicates(subset=[
            "countryiso3", "date", "market_id", "commodity_id",
            "pricetype", "unit", "priceflag", "currency", "price"
        ]).reset_index(drop=True)

    # 6. Type optimization for storage efficiency
    df["market_id"] = df["market_id"].astype("int32")
    df["commodity_id"] = df["commodity_id"].astype("int32")
    df["price"] = df["price"].astype("float64")
    df["usdprice"] = df["usdprice"].astype("float64")

    # 7. Unit standardization (Stage 5)
    mult, base_u = standardize_unit(df["unit"])
    df["unit_base_multiplier"] = mult.astype("float64")
    df["unit_base_type"] = base_u
    df["price_per_std_unit"] = np.where(
        df["unit_base_multiplier"].notna() & (df["unit_base_multiplier"] > 0),
        df["price"] / df["unit_base_multiplier"],
        np.nan,
    )
    df["usdprice_per_std_unit"] = np.where(
        df["unit_base_multiplier"].notna() & (df["unit_base_multiplier"] > 0) & df["usdprice"].notna(),
        df["usdprice"] / df["unit_base_multiplier"],
        np.nan,
    )

    # 8. Regime / Period tagging
    def assign_regime(y: int) -> str:
        if y <= 2019:
            return "Pre-Pandemic (2015-2019)"
        if y <= 2021:
            return "COVID-19 Shock (2020-2021)"
        if y <= 2023:
            return "Global Food & Energy Shock (2022-2023)"
        if y <= 2025:
            return "Post-Peak Adjustment (2024-2025)"
        return "Partial Year (2026)"

    df["period_regime"] = df["year"].map(assign_regime)

    # Save cleaned full dataset
    cleaned_path = DATASET_DIR / "wfp_food_prices_cleaned.parquet"
    df.to_parquet(cleaned_path, index=False)

    # 9. Build homogeneous monthly country-commodity panel for inflation & volatility
    # Exclude 2026-12 SYR anomaly from panel YoY/MoM series so lag-12 / lag-1 remain consistent
    panel_src = df[~df["is_2026_dec_anomaly"]].copy()
    panel_cols = [
        "countryiso3", "category", "commodity", "commodity_id",
        "pricetype", "unit", "unit_base_type", "currency",
        "is_food", "year", "month", "year_month", "date", "period_regime",
    ]
    panel = (
        panel_src.groupby(panel_cols, observed=True)
        .agg(
            market_count=("market_id", "nunique"),
            obs_count=("price", "size"),
            median_price=("price", "median"),
            mean_price=("price", "mean"),
            median_usdprice=("usdprice", "median"),
            mean_usdprice=("usdprice", "mean"),
            median_usd_std=("usdprice_per_std_unit", "median"),
        )
        .reset_index()
    )

    # Sort and compute matched YoY (exact same series 12 months prior) and MoM (1 month prior)
    series_key = ["countryiso3", "commodity_id", "pricetype", "unit", "currency"]
    panel = panel.sort_values(series_key + ["date"]).reset_index(drop=True)

    # Use integer month index (year*12 + month) to enforce exact 12-month and 1-month lag!
    panel["ym_idx"] = panel["year"].astype("int32") * 12 + panel["month"].astype("int32")

    g = panel.groupby(series_key, sort=False)
    panel["prev_ym_1"] = g["ym_idx"].shift(1)
    panel["prev_price_1"] = g["median_price"].shift(1)
    panel["prev_usd_1"] = g["median_usdprice"].shift(1)

    panel["prev_ym_12"] = g["ym_idx"].shift(12)
    # Wait: shift(12) only matches 12 months if no gaps! Instead, merge on exact ym_idx - 12 for 100% accuracy!
    lag12_df = panel[series_key + ["ym_idx", "median_price", "median_usdprice"]].copy()
    lag12_df["ym_idx"] = lag12_df["ym_idx"] + 12
    lag12_df = lag12_df.rename(columns={
        "median_price": "lag12_median_price",
        "median_usdprice": "lag12_median_usdprice",
    })
    panel = panel.merge(lag12_df, on=series_key + ["ym_idx"], how="left")

    # Exact 1-month MoM log return (only when consecutive month exists)
    consec_1m = (panel["ym_idx"] - panel["prev_ym_1"]) == 1
    panel["mom_local_pct"] = np.where(
        consec_1m & (panel["prev_price_1"] > 0),
        (panel["median_price"] / panel["prev_price_1"] - 1.0) * 100.0,
        np.nan,
    )
    panel["mom_log_ret_local"] = np.where(
        consec_1m & (panel["prev_price_1"] > 0) & (panel["median_price"] > 0),
        np.log(panel["median_price"] / panel["prev_price_1"]),
        np.nan,
    )
    panel["mom_log_ret_usd"] = np.where(
        consec_1m & panel["prev_usd_1"].notna() & (panel["prev_usd_1"] > 0) & panel["median_usdprice"].notna() & (panel["median_usdprice"] > 0),
        np.log(panel["median_usdprice"] / panel["prev_usd_1"]),
        np.nan,
    )

    # Exact 12-month YoY inflation
    panel["yoy_local_pct"] = np.where(
        panel["lag12_median_price"].notna() & (panel["lag12_median_price"] > 0),
        (panel["median_price"] / panel["lag12_median_price"] - 1.0) * 100.0,
        np.nan,
    )
    panel["yoy_usd_pct"] = np.where(
        panel["lag12_median_usdprice"].notna() & (panel["lag12_median_usdprice"] > 0) & panel["median_usdprice"].notna(),
        (panel["median_usdprice"] / panel["lag12_median_usdprice"] - 1.0) * 100.0,
        np.nan,
    )

    # Drop temporary helper columns
    panel = panel.drop(columns=["prev_ym_1", "prev_price_1", "prev_usd_1", "prev_ym_12"])

    panel_path = DATASET_DIR / "wfp_series_monthly_panel.parquet"
    panel.to_parquet(panel_path, index=False)

    # Validation & audit
    food_rows = int(df["is_food"].sum())
    std_food_rows = int((df["is_food"] & df["unit_base_multiplier"].notna()).sum())
    audit = {
        "raw_rows": raw_rows,
        "cleaned_rows": int(len(df)),
        "exact_dups_removed_after_trim": exact_dups_after_trim,
        "trimmed_whitespace": trimmed_counts,
        "national_aggregate_rows_filled_admin": national_agg_rows,
        "missing_usdprice_rows_retained_flagged": missing_usd_rows,
        "dec_2026_anomaly_rows_flagged": dec_2026_rows,
        "food_rows": food_rows,
        "non_food_rows": raw_rows - food_rows,
        "unit_standardized_food_rows": std_food_rows,
        "unit_standardized_food_pct": round(std_food_rows / food_rows * 100, 2),
        "panel_rows": int(len(panel)),
        "panel_with_yoy_local": int(panel["yoy_local_pct"].notna().sum()),
        "panel_with_yoy_usd": int(panel["yoy_usd_pct"].notna().sum()),
        "panel_with_mom_log_ret": int(panel["mom_log_ret_local"].notna().sum()),
        "outputs": {
            "cleaned_parquet": str(cleaned_path.relative_to(ROOT)),
            "panel_parquet": str(panel_path.relative_to(ROOT)),
        },
    }

    audit_path = DATASET_DIR / "cleaning_transformation_audit.json"
    with open(audit_path, "w", encoding="utf-8") as fh:
        json.dump(audit, fh, indent=2)

    print("Cleaning & Transformation complete.")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
