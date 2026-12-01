"""
Automated verification tests for WFP Global Food Prices analytical pipeline.
Reconciles cleaned/transformed data and analytical outputs against raw CSVs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from importlib import import_module

clean_mod = import_module("02_clean_and_transform")


def test_unit_standardization() -> None:
    units = pd.Series(["KG", "500 G", "100 KG", "L", "100 ML", "Pound", "Unit"])
    mult, base_u = clean_mod.standardize_unit(units)
    assert abs(mult.iloc[0] - 1.0) < 1e-9 and base_u.iloc[0] == "KG"
    assert abs(mult.iloc[1] - 0.5) < 1e-9 and base_u.iloc[1] == "KG"
    assert abs(mult.iloc[2] - 100.0) < 1e-9 and base_u.iloc[2] == "KG"
    assert abs(mult.iloc[3] - 1.0) < 1e-9 and base_u.iloc[3] == "L"
    assert abs(mult.iloc[4] - 0.1) < 1e-9 and base_u.iloc[4] == "L"
    assert abs(mult.iloc[5] - 0.45359237) < 1e-6 and base_u.iloc[5] == "KG"
    assert pd.isna(mult.iloc[6]) and base_u.iloc[6] == "OTHER"


def test_reconciliation_and_outputs() -> None:
    dataset_dir = ROOT / "dataset"
    prof = json.loads((dataset_dir / "profiling_report.json").read_text(encoding="utf-8"))
    audit = json.loads((dataset_dir / "cleaning_transformation_audit.json").read_text(encoding="utf-8"))
    summary = json.loads((dataset_dir / "analytics_summary.json").read_text(encoding="utf-8"))

    assert prof["total_rows"] == 3668967
    assert audit["raw_rows"] == prof["total_rows"]
    assert audit["cleaned_rows"] == prof["total_rows"]
    assert audit["food_rows"] + audit["non_food_rows"] == audit["cleaned_rows"]

    kpis = summary["overall_kpis"]
    assert kpis["total_raw_rows"] == audit["raw_rows"]
    assert kpis["total_valid_rows_excl_2026_12"] == audit["raw_rows"] - audit["dec_2026_anomaly_rows_flagged"]
    assert kpis["total_countries"] == 96
    assert len(summary["country_stats"]) == 96
    assert len(summary["category_stats"]) == 7  # 7 food categories
    assert sum(s["country_count"] for s in summary["risk_segments"]) == 96

    # Check share_of_high_infl_obs sums to ~100%
    share_sum = sum(c["share_of_high_infl_obs"] for c in summary["category_stats"])
    assert 99.8 <= share_sum <= 100.2, f"Unexpected category share sum: {share_sum}"


if __name__ == "__main__":
    test_unit_standardization()
    test_reconciliation_and_outputs()
    print("All analytical reconciliation and unit tests PASSED.")
