export interface MonthlyPoint {
  year_month: string;
  year: number;
  month: number;
  countries: number;
  series_count: number;
  median_yoy_local: number | null;
  p25_yoy_local: number | null;
  p75_yoy_local: number | null;
  p90_yoy_local: number | null;
  median_yoy_usd: number | null;
  pct_above_10_local: number | null;
  pct_above_25_local: number | null;
  chained_index_2016: number | null;
}

export interface RegimeStat {
  regime: string;
  countries: number;
  series_obs: number;
  median_yoy_local: number | null;
  p25_yoy_local: number | null;
  p75_yoy_local: number | null;
  median_yoy_usd: number | null;
  pct_above_10_local: number | null;
  ann_vol_local: number | null;
  ann_vol_usd: number | null;
}

export interface CategoryStat {
  category: string;
  countries: number;
  commodities: number;
  series_obs: number;
  median_yoy_local: number | null;
  median_yoy_usd: number | null;
  pct_above_10_local: number | null;
  share_of_high_infl_obs: number | null;
  ann_vol_local: number | null;
  ann_vol_usd: number | null;
}

export interface CountryStat {
  countryiso3: string;
  currency: string | null;
  raw_obs: number;
  food_obs: number;
  yoy_obs: number;
  markets: number;
  commodities: number;
  min_year: number;
  max_year: number;
  median_yoy_local: number | null;
  peak_monthly_median_yoy: number | null;
  median_yoy_usd: number | null;
  ann_vol_local: number | null;
  ann_vol_usd: number | null;
  pct_above_10_local: number | null;
  ex_rate_median_yoy: number | null;
  risk_segment: string;
  filtered_yoy_local: number | null;
  filtered_yoy_usd: number | null;
  filtered_ann_vol: number | null;
  filtered_pct_above_10: number | null;
}

export interface CommodityStat {
  commodity: string;
  category: string;
  countries: number;
  series_obs: number;
  median_yoy_local: number | null;
  median_yoy_usd: number | null;
  pct_above_10: number | null;
  ann_vol_local: number | null;
  median_usd_per_std_unit: number | null;
}

export interface RiskSegmentSummary {
  segment: string;
  country_count: number;
  median_yoy_local: number | null;
  median_ann_vol_local: number | null;
  median_yoy_usd: number | null;
}

export interface DashboardPayload {
  overall_kpis: {
    total_raw_rows: number;
    total_valid_rows_excl_2026_12: number;
    total_food_rows: number;
    total_countries: number;
    total_markets: number;
    total_food_commodities: number;
    date_min: string;
    date_max_valid: string;
    global_median_yoy_local: number;
    global_median_yoy_usd: number;
    global_pct_above_10_local: number;
    global_ann_vol_local: number;
    global_ann_vol_usd: number;
    peak_local_inflation_month: string;
    peak_local_inflation_median_yoy: number;
    peak_usd_inflation_month: string;
    peak_usd_inflation_median_yoy: number;
    latest_full_year_2025_median_yoy_local: number;
    latest_full_year_2025_median_yoy_usd: number;
    q1_2026_matched_yoy_local: number;
    q1_2026_matched_yoy_usd: number;
    high_or_crisis_countries: number;
  };
  active_kpis: {
    scope_label: string;
    median_yoy_local: number | null;
    median_yoy_usd: number | null;
    pct_above_10_local: number | null;
    ann_vol_local: number | null;
    ann_vol_usd: number | null;
    active_countries: number;
    high_risk_countries: number;
    peak_month: string;
    peak_yoy: number | null;
  };
  q1_matched_2025_vs_2026: {
    matched_series_months: number;
    matched_countries: number;
    q1_2025_median_yoy_local: number;
    q1_2026_median_yoy_local: number;
    q1_2025_median_yoy_usd: number;
    q1_2026_median_yoy_usd: number;
    q1_2025_pct_above_10: number;
    q1_2026_pct_above_10: number;
  };
  yearly_food_stats: Array<{
    year: number;
    countries: number;
    series_obs: number;
    median_yoy_local: number;
    median_yoy_usd: number;
    pct_above_10_local: number;
    ann_vol_local: number;
  }>;
  regime_stats: RegimeStat[];
  monthly_trend: MonthlyPoint[];
  category_stats: CategoryStat[];
  all_categories: string[];
  all_regimes: string[];
  all_segments: string[];
  all_countries: string[];
  countries: CountryStat[];
  risk_segments: RiskSegmentSummary[];
  top_commodities: CommodityStat[];
  pricetype_stats: Array<{
    pricetype: string;
    countries: number;
    series_obs: number;
    median_yoy_local: number;
    median_yoy_usd: number;
    ann_vol_local: number;
  }>;
  retail_wholesale_matched: {
    matched_pairs: number;
    matched_countries: number;
    median_retail_wholesale_spread_pct: number;
    p25_spread_pct: number;
    p75_spread_pct: number;
    retail_yoy_median: number;
    wholesale_yoy_median: number;
  };
  macro_correlations: Record<
    string,
    {
      n: number;
      spearman_r: number;
      spearman_p: number;
      pearson_winsorized_r: number;
    }
  >;
  statistical_tests: Record<string, { h_stat?: number; u_stat?: number; p_value: number }>;
}
