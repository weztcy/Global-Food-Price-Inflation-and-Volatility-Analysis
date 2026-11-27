"""
Validated analytical data service for Global Food Price Inflation and Volatility Analysis.
Serves filtered KPIs, trends, category/commodity comparisons, country risk profiles,
correlations, and evidence-backed insights from dataset/dashboard_data.json.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[3]
DATA_PATH = ROOT / "dataset" / "dashboard_data.json"

app = FastAPI(
    title="WFP Global Food Price Analytics Service",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def load_data() -> dict[str, Any]:
    if not DATA_PATH.exists():
        raise HTTPException(status_code=503, detail="Dataset analitik tidak ditemukan.")
    with open(DATA_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


REGIME_YEARS: dict[str, tuple[int, int]] = {
    "Pre-Pandemic (2015-2019)": (2015, 2019),
    "COVID-19 Shock (2020-2021)": (2020, 2021),
    "Global Food & Energy Shock (2022-2023)": (2022, 2023),
    "Post-Peak Adjustment (2024-2025)": (2024, 2025),
    "Partial Year (2026)": (2026, 2026),
}


class HealthResponse(BaseModel):
    status: str
    countries: int
    monthly_points: int


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    data = load_data()
    return HealthResponse(
        status="ok",
        countries=len(data.get("country_stats", [])),
        monthly_points=len(data.get("monthly_trend", [])),
    )


@app.get("/api/dashboard")
def get_dashboard(
    regime: str = Query("ALL", description="Filter by period regime"),
    segment: str = Query("ALL", description="Filter by country risk segment"),
    category: str = Query("ALL", description="Filter by food category"),
    country: str = Query("ALL", description="Filter by ISO3 country code"),
    search: str = Query("", description="Search country code or currency"),
) -> dict[str, Any]:
    data = load_data()

    valid_regimes = set(REGIME_YEARS.keys())
    if regime != "ALL" and regime not in valid_regimes:
        raise HTTPException(status_code=400, detail=f"Regime tidak valid: {regime}")

    # Filter monthly trend by regime
    monthly_trend = data["monthly_trend"]
    if regime != "ALL":
        y0, y1 = REGIME_YEARS[regime]
        monthly_trend = [m for m in monthly_trend if y0 <= m["year"] <= y1]

    # Filter yearly stats by regime
    yearly_stats = data["yearly_food_stats"]
    if regime != "ALL":
        y0, y1 = REGIME_YEARS[regime]
        yearly_stats = [y for y in yearly_stats if y0 <= y["year"] <= y1]

    # Filter category stats & category_year
    category_stats = data["category_stats"]
    if category != "ALL":
        valid_cats = {c["category"] for c in category_stats}
        if category not in valid_cats:
            raise HTTPException(status_code=400, detail=f"Kategori tidak valid: {category}")
        category_stats = [c for c in category_stats if c["category"] == category]

    # Filter countries by segment, country, search, and optionally recompute period-specific metrics
    countries_raw = data["country_stats"]
    cy_rows = data["country_year"]

    # Build period-aware override for countries when regime != ALL
    cy_by_country: dict[str, list[dict[str, Any]]] = {}
    if regime != "ALL":
        y0, y1 = REGIME_YEARS[regime]
        for r in cy_rows:
            if y0 <= r["year"] <= y1:
                cy_by_country.setdefault(r["countryiso3"], []).append(r)

    countries_filtered = []
    for c in countries_raw:
        if segment != "ALL" and c["risk_segment"] != segment:
            continue
        if country != "ALL" and c["countryiso3"] != country:
            continue
        if search:
            q = search.strip().upper()
            if q not in c["countryiso3"].upper() and q not in (c.get("currency") or "").upper():
                continue

        c_copy = dict(c)
        if regime != "ALL":
            rows = cy_by_country.get(c["countryiso3"], [])
            yoy_locs = [r["median_yoy_local"] for r in rows if r["median_yoy_local"] is not None]
            yoy_usds = [r["median_yoy_usd"] for r in rows if r["median_yoy_usd"] is not None]
            vols = [r["ann_vol_local"] for r in rows if r["ann_vol_local"] is not None]
            gt10s = [r["pct_above_10"] for r in rows if r["pct_above_10"] is not None]
            c_copy["filtered_yoy_local"] = round(statistics.median(yoy_locs), 2) if yoy_locs else None
            c_copy["filtered_yoy_usd"] = round(statistics.median(yoy_usds), 2) if yoy_usds else None
            c_copy["filtered_ann_vol"] = round(statistics.median(vols), 2) if vols else None
            c_copy["filtered_pct_above_10"] = round(statistics.median(gt10s), 2) if gt10s else None
        else:
            c_copy["filtered_yoy_local"] = c["median_yoy_local"]
            c_copy["filtered_yoy_usd"] = c["median_yoy_usd"]
            c_copy["filtered_ann_vol"] = c["ann_vol_local"]
            c_copy["filtered_pct_above_10"] = c["pct_above_10_local"]
        countries_filtered.append(c_copy)

    # Sort countries by filtered_yoy_local desc
    countries_filtered.sort(
        key=lambda x: (x["filtered_yoy_local"] is not None, x["filtered_yoy_local"] if x["filtered_yoy_local"] is not None else -9999),
        reverse=True,
    )

    # Compute dynamic KPI summary for active filters
    base_kpis = dict(data["overall_kpis"])
    if regime == "ALL" and segment == "ALL" and country == "ALL" and category == "ALL":
        active_kpis = {
            "scope_label": "Seluruh Periode (2015–2026) · 96 Negara",
            "median_yoy_local": base_kpis["global_median_yoy_local"],
            "median_yoy_usd": base_kpis["global_median_yoy_usd"],
            "pct_above_10_local": base_kpis["global_pct_above_10_local"],
            "ann_vol_local": base_kpis["global_ann_vol_local"],
            "ann_vol_usd": base_kpis["global_ann_vol_usd"],
            "active_countries": base_kpis["total_countries"],
            "high_risk_countries": base_kpis["high_or_crisis_countries"],
            "peak_month": base_kpis["peak_local_inflation_month"],
            "peak_yoy": base_kpis["peak_local_inflation_median_yoy"],
        }
    else:
        locs = [c["filtered_yoy_local"] for c in countries_filtered if c["filtered_yoy_local"] is not None]
        usds = [c["filtered_yoy_usd"] for c in countries_filtered if c["filtered_yoy_usd"] is not None]
        vols = [c["filtered_ann_vol"] for c in countries_filtered if c["filtered_ann_vol"] is not None]
        gt10 = [c["filtered_pct_above_10"] for c in countries_filtered if c["filtered_pct_above_10"] is not None]

        # If category selected and country/segment are ALL, pull category KPI
        if category != "ALL" and segment == "ALL" and country == "ALL" and regime == "ALL":
            cat_row = category_stats[0]
            active_kpis = {
                "scope_label": f"Kategori: {category}",
                "median_yoy_local": cat_row["median_yoy_local"],
                "median_yoy_usd": cat_row["median_yoy_usd"],
                "pct_above_10_local": cat_row["pct_above_10_local"],
                "ann_vol_local": cat_row["ann_vol_local"],
                "ann_vol_usd": cat_row["ann_vol_usd"],
                "active_countries": cat_row["countries"],
                "high_risk_countries": sum(
                    1 for c in countries_filtered if c["risk_segment"] in ("Hyperinflation / Crisis", "High Inflation & Volatility")
                ),
                "peak_month": base_kpis["peak_local_inflation_month"],
                "peak_yoy": base_kpis["peak_local_inflation_median_yoy"],
            }
        else:
            # Also reflect regime_stats exact values when only regime is filtered
            if regime != "ALL" and segment == "ALL" and country == "ALL" and category == "ALL":
                reg_row = next(r for r in data["regime_stats"] if r["regime"] == regime)
                active_kpis = {
                    "scope_label": regime,
                    "median_yoy_local": reg_row["median_yoy_local"],
                    "median_yoy_usd": reg_row["median_yoy_usd"],
                    "pct_above_10_local": reg_row["pct_above_10_local"],
                    "ann_vol_local": reg_row["ann_vol_local"],
                    "ann_vol_usd": reg_row["ann_vol_usd"],
                    "active_countries": reg_row["countries"],
                    "high_risk_countries": sum(
                        1 for c in countries_filtered if c["risk_segment"] in ("Hyperinflation / Crisis", "High Inflation & Volatility")
                    ),
                    "peak_month": max(monthly_trend, key=lambda m: m["median_yoy_local"] or -999)["year_month"] if monthly_trend else "-",
                    "peak_yoy": max((m["median_yoy_local"] or -999 for m in monthly_trend), default=None),
                }
            else:
                active_kpis = {
                    "scope_label": f"Filter Aktif ({len(countries_filtered)} negara)",
                    "median_yoy_local": round(statistics.median(locs), 2) if locs else None,
                    "median_yoy_usd": round(statistics.median(usds), 2) if usds else None,
                    "pct_above_10_local": round(statistics.median(gt10), 2) if gt10 else None,
                    "ann_vol_local": round(statistics.median(vols), 2) if vols else None,
                    "ann_vol_usd": None,
                    "active_countries": len(countries_filtered),
                    "high_risk_countries": sum(
                        1 for c in countries_filtered if c["risk_segment"] in ("Hyperinflation / Crisis", "High Inflation & Volatility")
                    ),
                    "peak_month": max(monthly_trend, key=lambda m: m["median_yoy_local"] or -999)["year_month"] if monthly_trend else "-",
                    "peak_yoy": max((m["median_yoy_local"] or -999 for m in monthly_trend), default=None),
                }

    # Filter commodities by category if selected
    commodities = data["top_commodities"]
    if category != "ALL":
        commodities = [cm for cm in commodities if cm["category"] == category]

    return {
        "overall_kpis": base_kpis,
        "active_kpis": active_kpis,
        "q1_matched_2025_vs_2026": data["q1_matched_2025_vs_2026"],
        "yearly_food_stats": yearly_stats,
        "regime_stats": data["regime_stats"],
        "monthly_trend": monthly_trend,
        "category_stats": category_stats,
        "all_categories": [c["category"] for c in data["category_stats"]],
        "all_regimes": [r["regime"] for r in data["regime_stats"]],
        "all_segments": [s["segment"] for s in data["risk_segments"]],
        "all_countries": sorted([c["countryiso3"] for c in data["country_stats"]]),
        "countries": countries_filtered,
        "risk_segments": data["risk_segments"],
        "top_commodities": commodities[:15],
        "pricetype_stats": data["pricetype_stats"],
        "retail_wholesale_matched": data["retail_wholesale_matched"],
        "macro_correlations": data["macro_correlations"],
        "statistical_tests": data["statistical_tests"],
    }
