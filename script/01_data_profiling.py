"""
Stage 2 & 3: Data Understanding, Profiling, and Quality Assessment
for WFP Global Food Prices Database (2015-2026).
Produces a detailed JSON profiling report in dataset/profiling_report.json.
"""

from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"


def main() -> None:
    files = sorted(DATASET_DIR.glob("wfp_food_prices_global_*.csv"))
    if not files:
        raise FileNotFoundError(f"No WFP CSV files found in {DATASET_DIR}")

    per_file_stats = []
    dfs = []
    for f in files:
        df_y = pd.read_csv(f, low_memory=False)
        per_file_stats.append({
            "file": f.name,
            "rows": int(len(df_y)),
            "cols": int(df_y.shape[1]),
            "columns": list(df_y.columns),
            "countries": int(df_y["countryiso3"].nunique()),
            "min_date": str(df_y["date"].min()),
            "max_date": str(df_y["date"].max()),
            "null_counts": {k: int(v) for k, v in df_y.isna().sum().items() if v > 0},
        })
        df_y["source_file"] = f.name
        dfs.append(df_y)

    df = pd.concat(dfs, ignore_index=True)
    total_rows = int(len(df))

    # Missing values across full dataset
    missing_summary = {}
    for col in df.columns:
        if col == "source_file":
            continue
        null_cnt = int(df[col].isna().sum())
        missing_summary[col] = {
            "null_count": null_cnt,
            "null_pct": round(null_cnt / total_rows * 100, 4),
            "nunique": int(df[col].nunique(dropna=True)),
            "dtype": str(df[col].dtype),
        }

    # Exact duplicates (excluding source_file)
    orig_cols = [c for c in df.columns if c != "source_file"]
    exact_dups = int(df.duplicated(subset=orig_cols).sum())

    # Composite key duplicates (countryiso3, date, market_id, commodity_id, pricetype, unit, priceflag)
    key_cols = ["countryiso3", "date", "market_id", "commodity_id", "pricetype", "unit", "priceflag"]
    key_dups = int(df.duplicated(subset=key_cols).sum())
    # Stronger key including currency
    key_cols_curr = key_cols + ["currency"]
    key_curr_dups = int(df.duplicated(subset=key_cols_curr).sum())

    # Date parsing check
    parsed_dates = pd.to_datetime(df["date"], errors="coerce")
    invalid_dates = int(parsed_dates.isna().sum())
    df["_year"] = parsed_dates.dt.year
    df["_month"] = parsed_dates.dt.month

    # 2026 monthly breakdown
    df_2026 = df[df["_year"] == 2026]
    months_2026 = (
        df_2026.groupby("_month")
        .agg(rows=("price", "size"), countries=("countryiso3", "nunique"))
        .reset_index()
        .to_dict(orient="records")
    )

    # Yearly breakdown
    yearly_summary = (
        df.groupby("_year")
        .agg(
            rows=("price", "size"),
            countries=("countryiso3", "nunique"),
            markets=("market_id", "nunique"),
            commodities=("commodity_id", "nunique"),
            months=("_month", "nunique"),
        )
        .reset_index()
        .to_dict(orient="records")
    )

    # Numeric validity
    price_num = pd.to_numeric(df["price"], errors="coerce")
    usd_num = pd.to_numeric(df["usdprice"], errors="coerce")
    invalid_price_nonnum = int(price_num.isna().sum() - df["price"].isna().sum())
    invalid_usd_nonnum = int(usd_num.isna().sum() - df["usdprice"].isna().sum())
    non_pos_price = int((price_num <= 0).sum())
    non_pos_usd = int((usd_num <= 0).sum())
    zero_price = int((price_num == 0).sum())
    neg_price = int((price_num < 0).sum())
    zero_usd = int((usd_num == 0).sum())
    neg_usd = int((usd_num < 0).sum())

    # Lat/Lon validity
    lat_num = pd.to_numeric(df["latitude"], errors="coerce")
    lon_num = pd.to_numeric(df["longitude"], errors="coerce")
    bad_lat = int(((lat_num < -90) | (lat_num > 90)).sum())
    bad_lon = int(((lon_num < -180) | (lon_num > 180)).sum())
    zero_coords = int(((lat_num == 0) & (lon_num == 0)).sum())

    # Category, pricetype, priceflag, unit distributions
    cat_dist = df["category"].value_counts(dropna=False).to_dict()
    pricetype_dist = df["pricetype"].value_counts(dropna=False).to_dict()
    priceflag_dist = df["priceflag"].value_counts(dropna=False).to_dict()
    top_units = df["unit"].value_counts(dropna=False).head(25).to_dict()
    total_unique_units = int(df["unit"].nunique(dropna=True))

    # Descriptive stats on price and usdprice (food vs non-food)
    food_mask = df["category"] != "non-food"
    stats = {}
    for label, mask in [("all", pd.Series(True, index=df.index)), ("food_only", food_mask), ("non_food", ~food_mask)]:
        sub_p = price_num[mask].dropna()
        sub_u = usd_num[mask].dropna()
        stats[label] = {
            "count": int(mask.sum()),
            "price": {
                "min": float(sub_p.min()),
                "p05": float(sub_p.quantile(0.05)),
                "p25": float(sub_p.quantile(0.25)),
                "median": float(sub_p.median()),
                "mean": float(sub_p.mean()),
                "p75": float(sub_p.quantile(0.75)),
                "p95": float(sub_p.quantile(0.95)),
                "p99": float(sub_p.quantile(0.99)),
                "max": float(sub_p.max()),
                "std": float(sub_p.std()),
            },
            "usdprice": {
                "min": float(sub_u.min()),
                "p05": float(sub_u.quantile(0.05)),
                "p25": float(sub_u.quantile(0.25)),
                "median": float(sub_u.median()),
                "mean": float(sub_u.mean()),
                "p75": float(sub_u.quantile(0.75)),
                "p95": float(sub_u.quantile(0.95)),
                "p99": float(sub_u.quantile(0.99)),
                "max": float(sub_u.max()),
                "std": float(sub_u.std()),
            },
        }

    # Outlier check (IQR on food usdprice & top extreme usdprice countries)
    food_u = usd_num[food_mask].dropna()
    q1, q3 = float(food_u.quantile(0.25)), float(food_u.quantile(0.75))
    iqr = q3 - q1
    upper_fence = q3 + 1.5 * iqr
    lower_fence = max(0.0, q1 - 1.5 * iqr)
    iqr_upper_outliers = int((food_u > upper_fence).sum())
    extreme_u = df.loc[food_mask & (usd_num > 100), ["countryiso3", "date", "commodity", "unit", "currency", "price", "usdprice"]].head(15)

    # Check whitespace/casing issues in key string columns
    ws_issues = {}
    for c in ["countryiso3", "category", "commodity", "unit", "pricetype", "priceflag", "currency"]:
        s = df[c].dropna().astype(str)
        ws_issues[c] = int((s != s.str.strip()).sum())

    report = {
        "total_rows": total_rows,
        "total_files": len(files),
        "per_file": per_file_stats,
        "missing_summary": missing_summary,
        "duplicates": {
            "exact_row_duplicates": exact_dups,
            "composite_key_duplicates": key_dups,
            "composite_key_with_currency_duplicates": key_curr_dups,
        },
        "validity": {
            "invalid_dates": invalid_dates,
            "invalid_price_nonnum": invalid_price_nonnum,
            "invalid_usd_nonnum": invalid_usd_nonnum,
            "zero_price": zero_price,
            "neg_price": neg_price,
            "non_pos_price": non_pos_price,
            "zero_usd": zero_usd,
            "neg_usd": neg_usd,
            "non_pos_usd": non_pos_usd,
            "bad_lat": bad_lat,
            "bad_lon": bad_lon,
            "zero_coords": zero_coords,
        },
        "whitespace_issues": ws_issues,
        "yearly_summary": yearly_summary,
        "months_2026": months_2026,
        "distributions": {
            "category": {str(k): int(v) for k, v in cat_dist.items()},
            "pricetype": {str(k): int(v) for k, v in pricetype_dist.items()},
            "priceflag": {str(k): int(v) for k, v in priceflag_dist.items()},
            "total_unique_units": total_unique_units,
            "top_25_units": {str(k): int(v) for k, v in top_units.items()},
        },
        "descriptive_stats": stats,
        "outliers_food_usdprice": {
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
            "upper_fence_1_5_iqr": upper_fence,
            "count_above_upper_fence": iqr_upper_outliers,
            "pct_above_upper_fence": round(iqr_upper_outliers / len(food_u) * 100, 4),
            "sample_above_100_usd": extreme_u.to_dict(orient="records"),
        },
    }

    out_path = DATASET_DIR / "profiling_report.json"
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(f"Profiling complete -> {out_path}")
    print(json.dumps({
        "total_rows": total_rows,
        "exact_dups": exact_dups,
        "key_dups": key_dups,
        "key_curr_dups": key_curr_dups,
        "validity": report["validity"],
        "nulls": {k: v["null_count"] for k, v in missing_summary.items() if v["null_count"] > 0},
        "months_2026": months_2026,
    }, indent=2))


if __name__ == "__main__":
    main()
