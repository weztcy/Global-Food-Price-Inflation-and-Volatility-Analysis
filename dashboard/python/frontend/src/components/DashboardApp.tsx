"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  Filter,
  Globe2,
  Layers,
  LayoutDashboard,
  Lightbulb,
  RotateCcw,
  Search,
  ShieldAlert,
  Table2,
  TrendingUp,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ComposedChart,
  Legend,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import type { CountryStat, DashboardPayload } from "@/types/dashboard";

const SEGMENT_COLORS: Record<string, string> = {
  "Hyperinflation / Crisis": "#ef4444",
  "High Inflation & Volatility": "#f59e0b",
  "Moderate Pressure": "#38bdf8",
  "Relatively Stable": "#10b981",
  "Insufficient Data": "#64748b",
};

const SEGMENT_LABELS_ID: Record<string, string> = {
  "Hyperinflation / Crisis": "Hiperinflasi / Krisis",
  "High Inflation & Volatility": "Inflasi & Volatilitas Tinggi",
  "Moderate Pressure": "Tekanan Moderat",
  "Relatively Stable": "Relatif Stabil",
};

const REGIME_LABELS_SHORT: Record<string, string> = {
  "Pre-Pandemic (2015-2019)": "Pra-Pandemi (2015–2019)",
  "COVID-19 Shock (2020-2021)": "Guncangan COVID-19 (2020–2021)",
  "Global Food & Energy Shock (2022-2023)": "Krisis Pangan & Energi (2022–2023)",
  "Post-Peak Adjustment (2024-2025)": "Penyesuaian Pasca-Puncak (2024–2025)",
  "Partial Year (2026)": "Tahun Parsial (2026)",
};

const CATEGORY_LABELS_ID: Record<string, string> = {
  "vegetables and fruits": "Sayuran & Buah",
  "oil and fats": "Minyak & Lemak",
  "pulses and nuts": "Kacang-kacangan",
  "meat, fish and eggs": "Daging, Ikan & Telur",
  "miscellaneous food": "Pangan Lainnya (Gula/Garam)",
  "cereals and tubers": "Serealia & Umbi-umbian",
  "milk and dairy": "Susu & Produk Olahan",
};

function fmtPct(v: number | null | undefined, digits = 2): string {
  if (v === null || v === undefined || Number.isNaN(v)) return "—";
  return `${v.toFixed(digits)}%`;
}

function fmtNum(v: number | null | undefined): string {
  if (v === null || v === undefined || Number.isNaN(v)) return "—";
  return v.toLocaleString("id-ID");
}

function SegmentBadge({ segment }: { segment: string }) {
  const color = SEGMENT_COLORS[segment] || "#64748b";
  const label = SEGMENT_LABELS_ID[segment] || segment;
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium border"
      style={{
        backgroundColor: `${color}18`,
        borderColor: `${color}45`,
        color,
      }}
    >
      <span className="h-1.5 w-1.5 rounded-full" style={{ backgroundColor: color }} />
      {label}
    </span>
  );
}

export default function DashboardApp() {
  const [data, setData] = useState<DashboardPayload | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const [regime, setRegime] = useState<string>("ALL");
  const [segment, setSegment] = useState<string>("ALL");
  const [category, setCategory] = useState<string>("ALL");
  const [country, setCountry] = useState<string>("ALL");
  const [search, setSearch] = useState<string>("");
  const [trendMode, setTrendMode] = useState<"yoy" | "index" | "breadth">("yoy");
  const [showAllCountries, setShowAllCountries] = useState<boolean>(false);
  const [sortField, setSortField] = useState<"filtered_yoy_local" | "filtered_ann_vol" | "peak_monthly_median_yoy" | "filtered_yoy_usd">("filtered_yoy_local");
  const [activeNav, setActiveNav] = useState<string>("ringkasan");

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const params = new URLSearchParams({
          regime,
          segment,
          category,
          country,
          search,
        });
        const res = await fetch(`/api/dashboard?${params.toString()}`, {
          signal: controller.signal,
        });
        if (!res.ok) {
          throw new Error(`Gagal memuat data analitik (${res.status})`);
        }
        const json: DashboardPayload = await res.json();
        setData(json);
      } catch (err) {
        if ((err as Error).name !== "AbortError") {
          setError((err as Error).message || "Terjadi kesalahan memuat data.");
        }
      } finally {
        setLoading(false);
      }
    }
    load();
    return () => controller.abort();
  }, [regime, segment, category, country, search]);

  const hasActiveFilter = regime !== "ALL" || segment !== "ALL" || category !== "ALL" || country !== "ALL" || search !== "";

  const resetFilters = () => {
    setRegime("ALL");
    setSegment("ALL");
    setCategory("ALL");
    setCountry("ALL");
    setSearch("");
  };

  const sortedCountries = useMemo(() => {
    if (!data) return [];
    return [...data.countries].sort((a, b) => {
      const av = a[sortField] ?? -9999;
      const bv = b[sortField] ?? -9999;
      return bv - av;
    });
  }, [data, sortField]);

  const visibleCountries = showAllCountries ? sortedCountries : sortedCountries.slice(0, 15);

  // Clipped scatter points so normal & crisis countries both remain readable
  const scatterData = useMemo(() => {
    if (!data) return [];
    return data.countries
      .filter((c) => c.filtered_yoy_local !== null && c.filtered_ann_vol !== null)
      .map((c) => ({
        countryiso3: c.countryiso3,
        currency: c.currency,
        yoy_raw: c.filtered_yoy_local as number,
        vol_raw: c.filtered_ann_vol as number,
        x: Math.min(Math.max(c.filtered_yoy_local as number, -15), 110),
        y: Math.min(c.filtered_ann_vol as number, 145),
        z: Math.max(c.markets, 5),
        segment: c.risk_segment,
      }));
  }, [data]);

  const navItems = [
    { id: "ringkasan", label: "Ringkasan KPI", icon: LayoutDashboard },
    { id: "tren", label: "Tren & Rezim", icon: TrendingUp },
    { id: "kategori", label: "Kategori & Komoditas", icon: Layers },
    { id: "risiko", label: "Risiko & Makro", icon: Activity },
    { id: "tabel", label: "Detail Negara", icon: Table2 },
    { id: "insights", label: "Insights & Rekomendasi", icon: Lightbulb },
  ];

  if (error && !data) {
    return (
      <div className="min-h-screen bg-[#080c14] flex items-center justify-center p-6">
        <div className="max-w-md w-full rounded-2xl bg-[#111928] border border-red-500/40 p-6 text-center">
          <AlertTriangle className="h-10 w-10 text-red-400 mx-auto mb-3" />
          <h2 className="text-lg font-semibold text-slate-100 mb-2">Layanan Data Belum Tersedia</h2>
          <p className="text-sm text-slate-400 mb-4">{error}</p>
          <button
            onClick={() => resetFilters()}
            className="px-4 py-2 rounded-lg bg-sky-500/20 text-sky-300 border border-sky-500/40 text-sm font-medium hover:bg-sky-500/30 transition"
          >
            Muat Ulang Data
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex bg-[#080c14] text-slate-100">
      {/* Persistent Left Sidebar (stretches full document height for clean full-page export) */}
      <aside className="w-64 shrink-0 bg-[#0d1320] border-r border-[#1e2c44] flex flex-col justify-between p-5">
        <div>
          <div className="flex items-center gap-3 pb-5 border-b border-[#1e2c44]">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-sky-500/25 to-indigo-500/25 border border-sky-400/30 flex items-center justify-center shrink-0">
              <Globe2 className="h-5 w-5 text-sky-400" />
            </div>
            <div>
              <div className="text-xs font-semibold uppercase tracking-wider text-sky-400">
                WFP Global Monitor
              </div>
              <div className="text-[11px] text-slate-400">Periode 2015–2026</div>
            </div>
          </div>

          <nav className="mt-5 space-y-1.5" aria-label="Navigasi Bagian Dashboard">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeNav === item.id;
              return (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  onClick={() => setActiveNav(item.id)}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition ${
                    isActive
                      ? "bg-sky-500/15 text-sky-300 border border-sky-500/30"
                      : "text-slate-400 hover:text-slate-100 hover:bg-[#141d2f] border border-transparent"
                  }`}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </a>
              );
            })}
          </nav>

          {/* Compact Scope & Benchmark Summary inside Sidebar */}
          {data && (
            <div className="mt-6 rounded-xl bg-[#111928] border border-[#1e2c44] p-4 space-y-3">
              <div className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                Cakupan Observasi
              </div>
              <div className="space-y-2 text-xs">
                <div className="flex justify-between">
                  <span className="text-slate-400">Observasi Mentah</span>
                  <span className="font-mono tabular-nums text-slate-200">
                    {fmtNum(data.overall_kpis.total_raw_rows)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Observasi Pangan</span>
                  <span className="font-mono tabular-nums text-slate-200">
                    {fmtNum(data.overall_kpis.total_food_rows)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Negara / Pasar</span>
                  <span className="font-mono tabular-nums text-slate-200">
                    {data.overall_kpis.total_countries} / {fmtNum(data.overall_kpis.total_markets)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Komoditas Pangan</span>
                  <span className="font-mono tabular-nums text-slate-200">
                    {data.overall_kpis.total_food_commodities}
                  </span>
                </div>
              </div>
              <div className="pt-2 border-t border-[#1e2c44] text-[11px] text-slate-400 leading-relaxed">
                Metrik inflasi dihitung secara berpasangan (matched-series YoY) untuk mencegah bias campuran negara dan satuan.
              </div>
            </div>
          )}
        </div>

        <div className="pt-6 border-t border-[#1e2c44] text-[11px] text-slate-500 space-y-1">
          <div className="font-medium text-slate-400">Sumber Data</div>
          <div>World Food Programme (WFP) Global Food Prices Database</div>
          <div>Pembaruan Tervalidasi: Mei 2026</div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-6 lg:p-7 space-y-6">
        {/* Header & Business Context */}
        <header id="ringkasan" className="rounded-2xl bg-[#111928] border border-[#1e2c44] p-5 lg:p-6">
          <div className="flex flex-col xl:flex-row xl:items-center xl:justify-between gap-4">
            <div>
              <div className="flex flex-wrap items-center gap-2 mb-2">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-sky-500/15 border border-sky-500/30 px-2.5 py-0.5 text-xs font-medium text-sky-300">
                  Executive Summary · 2015–2026
                </span>
                <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 border border-emerald-500/30 px-2.5 py-0.5 text-xs font-medium text-emerald-300">
                  96 Negara · 4.629 Pasar
                </span>
                {data && (
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-800 border border-slate-700 px-2.5 py-0.5 text-xs text-slate-300">
                    Cakupan Aktif: {data.active_kpis.scope_label}
                  </span>
                )}
              </div>
              <h1 className="text-2xl lg:text-3xl font-bold tracking-tight text-white">
                Global Food Price Inflation and Volatility Analysis
              </h1>
              <p className="mt-1.5 text-sm text-slate-400 max-w-4xl">
                Pemantauan tren inflasi tahunan (YoY) dalam mata uang lokal dan USD, volatilitas bulanan berjenjang,
                ketimpangan antar kategori pangan, serta transmisi kurs dan bahan bakar terhadap stabilitas harga pasar.
              </p>
            </div>

            {data && (
              <div className="shrink-0 rounded-xl bg-[#0d1320] border border-[#1e2c44] px-4 py-3 text-xs space-y-1">
                <div className="text-slate-400">Perbandingan Setara Q1 2026 vs Q1 2025</div>
                <div className="flex items-center gap-3 font-mono tabular-nums">
                  <span className="text-emerald-400 font-semibold">
                    Lokal: {fmtPct(data.q1_matched_2025_vs_2026.q1_2026_median_yoy_local)}
                  </span>
                  <span className="text-slate-500">(vs {fmtPct(data.q1_matched_2025_vs_2026.q1_2025_median_yoy_local)})</span>
                </div>
                <div className="flex items-center gap-3 font-mono tabular-nums">
                  <span className="text-violet-400 font-semibold">
                    USD: {fmtPct(data.q1_matched_2025_vs_2026.q1_2026_median_yoy_usd)}
                  </span>
                  <span className="text-slate-500">(vs {fmtPct(data.q1_matched_2025_vs_2026.q1_2025_median_yoy_usd)})</span>
                </div>
              </div>
            )}
          </div>

          {/* Global Filter Controls */}
          <div className="mt-5 pt-4 border-t border-[#1e2c44] grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            <div>
              <label className="block text-[11px] font-medium uppercase tracking-wider text-slate-400 mb-1">
                Rezim Periode
              </label>
              <select
                value={regime}
                onChange={(e) => setRegime(e.target.value)}
                className="w-full rounded-lg bg-[#0d1320] border border-[#253552] px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-400"
              >
                <option value="ALL">Semua Periode (2015–2026)</option>
                {data?.all_regimes.map((r) => (
                  <option key={r} value={r}>
                    {REGIME_LABELS_SHORT[r] || r}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-medium uppercase tracking-wider text-slate-400 mb-1">
                Segmen Risiko Negara
              </label>
              <select
                value={segment}
                onChange={(e) => setSegment(e.target.value)}
                className="w-full rounded-lg bg-[#0d1320] border border-[#253552] px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-400"
              >
                <option value="ALL">Semua Segmen (96 Negara)</option>
                {data?.all_segments.map((s) => (
                  <option key={s} value={s}>
                    {SEGMENT_LABELS_ID[s] || s}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-medium uppercase tracking-wider text-slate-400 mb-1">
                Kategori Pangan
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full rounded-lg bg-[#0d1320] border border-[#253552] px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-400"
              >
                <option value="ALL">Semua 7 Kategori Pangan</option>
                {data?.all_categories.map((c) => (
                  <option key={c} value={c}>
                    {CATEGORY_LABELS_ID[c] || c}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-medium uppercase tracking-wider text-slate-400 mb-1">
                Filter Negara (ISO3)
              </label>
              <select
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                className="w-full rounded-lg bg-[#0d1320] border border-[#253552] px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-400"
              >
                <option value="ALL">Semua Negara</option>
                {data?.all_countries.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-end gap-2">
              <div className="relative flex-1">
                <Search className="h-3.5 w-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Cari kode/kurs..."
                  className="w-full rounded-lg bg-[#0d1320] border border-[#253552] pl-8 pr-3 py-2 text-xs text-slate-200 placeholder:text-slate-500 focus:outline-none focus:border-sky-400"
                />
              </div>
              {hasActiveFilter && (
                <button
                  onClick={resetFilters}
                  title="Reset Filter"
                  className="inline-flex items-center gap-1 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-600 px-3 py-2 text-xs text-slate-200 transition"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  Reset
                </button>
              )}
            </div>
          </div>
        </header>

        {/* Loading skeleton indicator without hiding layout */}
        {loading && !data ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="h-32 rounded-2xl bg-[#111928] border border-[#1e2c44] animate-pulse" />
            ))}
          </div>
        ) : data ? (
          <>
            {/* KPI Cards Row */}
            <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">
              <div className="rounded-2xl bg-[#111928] border border-[#1e2c44] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Median Inflasi YoY (Lokal)</span>
                  <TrendingUp className="h-4 w-4 text-sky-400" />
                </div>
                <div className="mt-2 text-2xl lg:text-3xl font-bold font-mono tabular-nums text-sky-400">
                  {fmtPct(data.active_kpis.median_yoy_local)}
                </div>
                <div className="mt-2 text-[11px] text-slate-400">
                  Puncak bulanan:{" "}
                  <span className="text-slate-200 font-medium">
                    {data.active_kpis.peak_month} ({fmtPct(data.active_kpis.peak_yoy)})
                  </span>
                </div>
              </div>

              <div className="rounded-2xl bg-[#111928] border border-[#1e2c44] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Median Inflasi YoY (USD)</span>
                  <Globe2 className="h-4 w-4 text-violet-400" />
                </div>
                <div className="mt-2 text-2xl lg:text-3xl font-bold font-mono tabular-nums text-violet-400">
                  {fmtPct(data.active_kpis.median_yoy_usd)}
                </div>
                <div className="mt-2 text-[11px] text-slate-400">
                  Puncak USD:{" "}
                  <span className="text-slate-200 font-medium">
                    {data.overall_kpis.peak_usd_inflation_month} ({fmtPct(data.overall_kpis.peak_usd_inflation_median_yoy)})
                  </span>
                </div>
              </div>

              <div className="rounded-2xl bg-[#111928] border border-[#1e2c44] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Volatilitas Tahunan (Lokal)</span>
                  <Activity className="h-4 w-4 text-amber-400" />
                </div>
                <div className="mt-2 text-2xl lg:text-3xl font-bold font-mono tabular-nums text-amber-400">
                  {fmtPct(data.active_kpis.ann_vol_local)}
                </div>
                <div className="mt-2 text-[11px] text-slate-400">
                  Volatilitas USD:{" "}
                  <span className="text-slate-200 font-medium">
                    {fmtPct(data.active_kpis.ann_vol_usd ?? data.overall_kpis.global_ann_vol_usd)}
                  </span>
                </div>
              </div>

              <div className="rounded-2xl bg-[#111928] border border-[#1e2c44] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Prevalensi Inflasi &gt;10% YoY</span>
                  <BarChart3 className="h-4 w-4 text-rose-400" />
                </div>
                <div className="mt-2 text-2xl lg:text-3xl font-bold font-mono tabular-nums text-rose-400">
                  {fmtPct(data.active_kpis.pct_above_10_local)}
                </div>
                <div className="mt-2 text-[11px] text-slate-400">
                  Porsi seri pangan dengan lonjakan &gt;10% YoY
                </div>
              </div>

              <div className="rounded-2xl bg-[#111928] border border-[#1e2c44] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Negara Risiko Tinggi / Krisis</span>
                  <ShieldAlert className="h-4 w-4 text-red-400" />
                </div>
                <div className="mt-2 text-2xl lg:text-3xl font-bold font-mono tabular-nums text-slate-100">
                  {data.active_kpis.high_risk_countries}{" "}
                  <span className="text-sm font-normal text-slate-400">/ {data.active_kpis.active_countries}</span>
                </div>
                <div className="mt-2 text-[11px] text-slate-400">
                  15 negara masuk kategori Hiperinflasi / Krisis
                </div>
              </div>
            </section>

            {/* Section 2: Trend & Regime Comparison */}
            <section id="tren" className="grid grid-cols-1 xl:grid-cols-12 gap-5">
              {/* Monthly Trend Chart (8 cols) */}
              <div className="xl:col-span-8 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5">
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-4">
                  <div>
                    <h2 className="text-base font-semibold text-white">
                      Dinamika Inflasi Pangan Global Bulanan (Mata Uang Lokal vs USD)
                    </h2>
                    <p className="text-xs text-slate-400 mt-0.5">
                      Median seri bulanan (cakupan ≥20 negara/bulan) · Puncak USD Mei 2022 (8,51%), puncak lokal Agustus 2022 (19,12%)
                    </p>
                  </div>
                  <div className="inline-flex rounded-lg bg-[#0d1320] border border-[#1e2c44] p-1 text-xs shrink-0">
                    <button
                      onClick={() => setTrendMode("yoy")}
                      className={`px-2.5 py-1 rounded-md transition ${
                        trendMode === "yoy" ? "bg-sky-500/20 text-sky-300 font-medium" : "text-slate-400 hover:text-slate-200"
                      }`}
                    >
                      Inflasi YoY (%)
                    </button>
                    <button
                      onClick={() => setTrendMode("breadth")}
                      className={`px-2.5 py-1 rounded-md transition ${
                        trendMode === "breadth" ? "bg-sky-500/20 text-sky-300 font-medium" : "text-slate-400 hover:text-slate-200"
                      }`}
                    >
                      Sebaran &gt;10%
                    </button>
                    <button
                      onClick={() => setTrendMode("index")}
                      className={`px-2.5 py-1 rounded-md transition ${
                        trendMode === "index" ? "bg-sky-500/20 text-sky-300 font-medium" : "text-slate-400 hover:text-slate-200"
                      }`}
                    >
                      Indeks Berantai
                    </button>
                  </div>
                </div>

                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    {trendMode === "yoy" ? (
                      <AreaChart data={data.monthly_trend} margin={{ top: 10, right: 16, left: -10, bottom: 0 }}>
                        <defs>
                          <linearGradient id="gradLocal" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#38bdf8" stopOpacity={0.35} />
                            <stop offset="95%" stopColor="#38bdf8" stopOpacity={0.0} />
                          </linearGradient>
                          <linearGradient id="gradUsd" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#a78bfa" stopOpacity={0.28} />
                            <stop offset="95%" stopColor="#a78bfa" stopOpacity={0.0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1e2c44" />
                        <XAxis dataKey="year_month" stroke="#64748b" tick={{ fontSize: 11 }} minTickGap={28} />
                        <YAxis stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `${v}%`} />
                        <Tooltip
                          contentStyle={{ backgroundColor: "#0d1320", borderColor: "#253552", borderRadius: 10, fontSize: 12 }}
                          formatter={(val: number, name: string) => [`${val?.toFixed(2)}%`, name]}
                        />
                        <Legend wrapperStyle={{ fontSize: 12 }} />
                        <ReferenceLine y={0} stroke="#475569" strokeDasharray="2 2" />
                        <Area
                          type="monotone"
                          dataKey="median_yoy_local"
                          name="Median YoY Lokal (%)"
                          stroke="#38bdf8"
                          strokeWidth={2.2}
                          fill="url(#gradLocal)"
                        />
                        <Area
                          type="monotone"
                          dataKey="median_yoy_usd"
                          name="Median YoY USD (%)"
                          stroke="#a78bfa"
                          strokeWidth={2}
                          fill="url(#gradUsd)"
                        />
                      </AreaChart>
                    ) : trendMode === "breadth" ? (
                      <AreaChart data={data.monthly_trend} margin={{ top: 10, right: 16, left: -10, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1e2c44" />
                        <XAxis dataKey="year_month" stroke="#64748b" tick={{ fontSize: 11 }} minTickGap={28} />
                        <YAxis stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `${v}%`} />
                        <Tooltip
                          contentStyle={{ backgroundColor: "#0d1320", borderColor: "#253552", borderRadius: 10, fontSize: 12 }}
                          formatter={(val: number, name: string) => [`${val?.toFixed(1)}%`, name]}
                        />
                        <Legend wrapperStyle={{ fontSize: 12 }} />
                        <Area
                          type="monotone"
                          dataKey="pct_above_10_local"
                          name="% Seri Inflasi >10% YoY"
                          stroke="#f59e0b"
                          fill="#f59e0b30"
                          strokeWidth={2}
                        />
                        <Area
                          type="monotone"
                          dataKey="pct_above_25_local"
                          name="% Seri Inflasi >25% YoY"
                          stroke="#ef4444"
                          fill="#ef444430"
                          strokeWidth={2}
                        />
                      </AreaChart>
                    ) : (
                      <AreaChart data={data.monthly_trend} margin={{ top: 10, right: 16, left: -5, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1e2c44" />
                        <XAxis dataKey="year_month" stroke="#64748b" tick={{ fontSize: 11 }} minTickGap={28} />
                        <YAxis stroke="#64748b" tick={{ fontSize: 11 }} />
                        <Tooltip
                          contentStyle={{ backgroundColor: "#0d1320", borderColor: "#253552", borderRadius: 10, fontSize: 12 }}
                          formatter={(val: number) => [val?.toFixed(1), "Indeks Harga Lokal (Jan 2016 = 100)"]}
                        />
                        <Area
                          type="monotone"
                          dataKey="chained_index_2016"
                          name="Indeks Harga Pangan Berantai (Jan 2016 = 100)"
                          stroke="#10b981"
                          fill="#10b98130"
                          strokeWidth={2.2}
                        />
                      </AreaChart>
                    )}
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Regime Comparison Chart (4 cols) */}
              <div className="xl:col-span-4 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5 flex flex-col justify-between">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Perbandingan 5 Rezim Periode
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Inflasi mereda di 2024–2025 (3,84%), namun volatilitas tetap tinggi (28,62% vs pra-pandemi 25,61%)
                  </p>
                </div>

                <div className="h-64 w-full mt-2">
                  <ResponsiveContainer width="100%" height="100%">
                    <ComposedChart
                      data={data.regime_stats.map((r) => ({
                        ...r,
                        short_name:
                          r.regime.includes("Pre-")
                            ? "15-19"
                            : r.regime.includes("COVID")
                            ? "20-21"
                            : r.regime.includes("Shock")
                            ? "22-23"
                            : r.regime.includes("Post")
                            ? "24-25"
                            : "2026*",
                      }))}
                      margin={{ top: 10, right: 8, left: -14, bottom: 0 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e2c44" />
                      <XAxis dataKey="short_name" stroke="#64748b" tick={{ fontSize: 11 }} />
                      <YAxis stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `${v}%`} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#0d1320", borderColor: "#253552", borderRadius: 10, fontSize: 12 }}
                        formatter={(val: number, name: string) => [`${val?.toFixed(2)}%`, name]}
                      />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                      <Bar dataKey="median_yoy_local" name="YoY Lokal (%)" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="median_yoy_usd" name="YoY USD (%)" fill="#a78bfa" radius={[4, 4, 0, 0]} />
                      <Line type="monotone" dataKey="ann_vol_local" name="Volatilitas (%)" stroke="#f59e0b" strokeWidth={2.2} dot={{ r: 3.5 }} />
                    </ComposedChart>
                  </ResponsiveContainer>
                </div>

                <div className="mt-2 pt-2 border-t border-[#1e2c44] flex items-center justify-between text-[11px] text-slate-400">
                  <span>Uji Kruskal-Wallis lintas rezim:</span>
                  <span className="font-mono text-emerald-400">H = 6.082,5 (p &lt; 0,0001)</span>
                </div>
              </div>
            </section>

            {/* Section 3: Category & Commodity Breakdown */}
            <section id="kategori" className="grid grid-cols-1 xl:grid-cols-12 gap-5">
              {/* Category Comparison (6 cols) */}
              <div className="xl:col-span-6 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5">
                <div className="mb-4">
                  <h2 className="text-base font-semibold text-white">
                    Inflasi & Volatilitas per Kategori Pangan
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Sayuran & buah mencatat volatilitas tertinggi (83,9%), sementara serealia menyumbang 37,3% kejadian inflasi &gt;10%
                  </p>
                </div>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      layout="vertical"
                      data={data.category_stats.map((c) => ({
                        ...c,
                        label: CATEGORY_LABELS_ID[c.category] || c.category,
                      }))}
                      margin={{ top: 4, right: 20, left: 20, bottom: 4 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e2c44" horizontal={false} />
                      <XAxis type="number" stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `${v}%`} />
                      <YAxis type="category" dataKey="label" stroke="#cbd5e1" tick={{ fontSize: 11 }} width={140} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#0d1320", borderColor: "#253552", borderRadius: 10, fontSize: 12 }}
                        formatter={(val: number, name: string) => [`${val?.toFixed(2)}%`, name]}
                      />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                      <Bar dataKey="median_yoy_local" name="Median YoY Lokal (%)" fill="#38bdf8" radius={[0, 4, 4, 0]} />
                      <Bar dataKey="ann_vol_local" name="Volatilitas Tahunan (%)" fill="#f59e0b" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Top Commodities Benchmark (6 cols) */}
              <div className="xl:col-span-6 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5">
                <div className="mb-4">
                  <h2 className="text-base font-semibold text-white">
                    Top 10 Komoditas Pangan Paling Banyak Dipantau
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Perbandingan median inflasi YoY lokal (%) dan sebaran kejadian lonjakan harga (&gt;10% YoY)
                  </p>
                </div>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      layout="vertical"
                      data={data.top_commodities.slice(0, 10)}
                      margin={{ top: 4, right: 20, left: 10, bottom: 4 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e2c44" horizontal={false} />
                      <XAxis type="number" stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `${v}%`} />
                      <YAxis type="category" dataKey="commodity" stroke="#cbd5e1" tick={{ fontSize: 11 }} width={145} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#0d1320", borderColor: "#253552", borderRadius: 10, fontSize: 12 }}
                        formatter={(val: number, name: string) => [`${val?.toFixed(2)}%`, name]}
                      />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                      <Bar dataKey="median_yoy_local" name="Median YoY Lokal (%)" fill="#38bdf8" radius={[0, 4, 4, 0]} />
                      <Bar dataKey="pct_above_10" name="% Observasi >10% YoY" fill="#a78bfa" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </section>

            {/* Section 4: Risk Segmentation & Macro Drivers */}
            <section id="risiko" className="grid grid-cols-1 xl:grid-cols-12 gap-5">
              {/* Scatter Risk Quadrant (7 cols) */}
              <div className="xl:col-span-7 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5">
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 mb-3">
                  <div>
                    <h2 className="text-base font-semibold text-white">
                      Pemetaan Kuadran Risiko 96 Negara (Inflasi vs Volatilitas)
                    </h2>
                    <p className="text-xs text-slate-400 mt-0.5">
                      Sumbu X: Median Inflasi YoY Lokal (dibatasi 110% untuk keterbacaan) · Sumbu Y: Volatilitas Tahunan (%) · Ukuran: Jumlah Pasar
                    </p>
                  </div>
                </div>

                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <ScatterChart margin={{ top: 10, right: 16, bottom: 10, left: -10 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e2c44" />
                      <XAxis
                        type="number"
                        dataKey="x"
                        name="Median YoY Lokal"
                        stroke="#64748b"
                        tick={{ fontSize: 11 }}
                        tickFormatter={(v) => `${v}%`}
                      />
                      <YAxis
                        type="number"
                        dataKey="y"
                        name="Volatilitas Tahunan"
                        stroke="#64748b"
                        tick={{ fontSize: 11 }}
                        tickFormatter={(v) => `${v}%`}
                      />
                      <ZAxis type="number" dataKey="z" range={[45, 320]} />
                      <ReferenceLine x={10} stroke="#f59e0b" strokeDasharray="3 3" />
                      <ReferenceLine y={35} stroke="#f59e0b" strokeDasharray="3 3" />
                      <Tooltip
                        cursor={{ strokeDasharray: "3 3" }}
                        contentStyle={{ backgroundColor: "#0d1320", borderColor: "#253552", borderRadius: 10, fontSize: 12 }}
                        content={({ active, payload }) => {
                          if (!active || !payload || !payload.length) return null;
                          const pt = payload[0].payload;
                          return (
                            <div className="rounded-xl bg-[#0d1320] border border-[#253552] p-3 text-xs space-y-1 shadow-xl">
                              <div className="font-bold text-white">
                                {pt.countryiso3} ({pt.currency || "—"})
                              </div>
                              <div className="text-slate-300">
                                Segmen: <span className="font-medium">{SEGMENT_LABELS_ID[pt.segment] || pt.segment}</span>
                              </div>
                              <div className="text-sky-300 font-mono">Median YoY Lokal: {pt.yoy_raw.toFixed(2)}%</div>
                              <div className="text-amber-300 font-mono">Volatilitas: {pt.vol_raw.toFixed(2)}%</div>
                            </div>
                          );
                        }}
                      />
                      <Scatter data={scatterData} name="Negara">
                        {scatterData.map((entry, idx) => (
                          <Cell key={idx} fill={SEGMENT_COLORS[entry.segment] || "#64748b"} fillOpacity={0.82} />
                        ))}
                      </Scatter>
                    </ScatterChart>
                  </ResponsiveContainer>
                </div>

                {/* Risk Segment Pills */}
                <div className="mt-3 grid grid-cols-2 sm:grid-cols-4 gap-2">
                  {data.risk_segments.map((seg) => (
                    <button
                      key={seg.segment}
                      onClick={() => setSegment(segment === seg.segment ? "ALL" : seg.segment)}
                      className={`rounded-xl border p-2.5 text-left transition ${
                        segment === seg.segment
                          ? "bg-[#1a263d] border-sky-400"
                          : "bg-[#0d1320] border-[#1e2c44] hover:border-slate-600"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span
                          className="h-2 w-2 rounded-full"
                          style={{ backgroundColor: SEGMENT_COLORS[seg.segment] }}
                        />
                        <span className="font-mono text-sm font-bold text-white">{seg.country_count} negara</span>
                      </div>
                      <div className="mt-1 text-[11px] font-medium text-slate-300 truncate">
                        {SEGMENT_LABELS_ID[seg.segment] || seg.segment}
                      </div>
                      <div className="text-[10px] text-slate-400 font-mono">
                        Med YoY: {fmtPct(seg.median_yoy_local, 1)}
                      </div>
                    </button>
                  ))}
                </div>
              </div>

              {/* Macro Drivers & Market Channel (5 cols) */}
              <div className="xl:col-span-5 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5 flex flex-col justify-between space-y-4">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Penggerak Makro & Struktur Pasar (Retail vs Wholesale)
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Asosiasi pergerakan inflasi pangan terhadap pelemahan kurs, harga bahan bakar, dan saluran distribusi
                  </p>
                </div>

                <div className="space-y-3">
                  {/* Correlation 1 */}
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-medium text-slate-200">
                        Inflasi Pangan Lokal vs Depresiasi Kurs (USD/LCU)
                      </span>
                      <span className="font-mono text-sm font-bold text-sky-400">
                        r = {data.macro_correlations.food_local_vs_exchange_rate?.spearman_r.toFixed(2)}
                      </span>
                    </div>
                    <div className="mt-2 h-2 w-full rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className="h-full bg-sky-400 rounded-full"
                        style={{ width: `${(data.macro_correlations.food_local_vs_exchange_rate?.spearman_r || 0) * 100}%` }}
                      />
                    </div>
                    <div className="mt-1.5 flex justify-between text-[11px] text-slate-400">
                      <span>Spearman Rank (n = {fmtNum(data.macro_correlations.food_local_vs_exchange_rate?.n)})</span>
                      <span>Pearson winsorized: {data.macro_correlations.food_local_vs_exchange_rate?.pearson_winsorized_r.toFixed(2)}</span>
                    </div>
                  </div>

                  {/* Correlation 2 */}
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-medium text-slate-200">
                        Inflasi Pangan Lokal vs Harga Bahan Bakar (Fuel)
                      </span>
                      <span className="font-mono text-sm font-bold text-amber-400">
                        r = {data.macro_correlations.food_local_vs_fuel_local?.spearman_r.toFixed(2)}
                      </span>
                    </div>
                    <div className="mt-2 h-2 w-full rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className="h-full bg-amber-400 rounded-full"
                        style={{ width: `${(data.macro_correlations.food_local_vs_fuel_local?.spearman_r || 0) * 100}%` }}
                      />
                    </div>
                    <div className="mt-1.5 flex justify-between text-[11px] text-slate-400">
                      <span>Spearman Rank (n = {fmtNum(data.macro_correlations.food_local_vs_fuel_local?.n)})</span>
                      <span>Pearson winsorized: {data.macro_correlations.food_local_vs_fuel_local?.pearson_winsorized_r.toFixed(2)}</span>
                    </div>
                  </div>

                  {/* Retail vs Wholesale Spread */}
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs font-semibold text-slate-200">
                        Perbandingan Retail vs Wholesale
                      </span>
                      <span className="rounded-full bg-violet-500/15 border border-violet-500/30 px-2 py-0.5 text-[11px] font-mono text-violet-300">
                        Spread Median: +{fmtPct(data.retail_wholesale_matched.median_retail_wholesale_spread_pct)}
                      </span>
                    </div>
                    <div className="grid grid-cols-2 gap-3 text-xs">
                      {data.pricetype_stats.map((pt) => (
                        <div key={pt.pricetype} className="rounded-lg bg-[#111928] border border-[#1e2c44] p-2.5">
                          <div className="text-slate-400 text-[11px]">{pt.pricetype} ({pt.countries} negara)</div>
                          <div className="mt-1 font-mono font-semibold text-white">
                            YoY: {fmtPct(pt.median_yoy_local)}
                          </div>
                          <div className="text-[11px] text-amber-300 font-mono">
                            Vol: {fmtPct(pt.ann_vol_local)}
                          </div>
                        </div>
                      ))}
                    </div>
                    <div className="mt-2 text-[11px] text-slate-400">
                      Dievaluasi pada {fmtNum(data.retail_wholesale_matched.matched_pairs)} pasangan pasar cocok (IQR spread {fmtPct(data.retail_wholesale_matched.p25_spread_pct)}–{fmtPct(data.retail_wholesale_matched.p75_spread_pct)}).
                    </div>
                  </div>
                </div>
              </div>
            </section>

            {/* Section 5: Interactive Country Table */}
            <section id="tabel" className="rounded-2xl bg-[#111928] border border-[#1e2c44] p-5">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-4">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Profil Inflasi & Volatilitas Pangan per Negara ({sortedCountries.length} Negara)
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Klik header kolom untuk mengurutkan · Metrik menyesuaikan filter Rezim Periode yang aktif
                  </p>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <Filter className="h-3.5 w-3.5 text-slate-400" />
                  <span className="text-slate-400">Urutkan:</span>
                  <select
                    value={sortField}
                    onChange={(e) => setSortField(e.target.value as typeof sortField)}
                    className="rounded-lg bg-[#0d1320] border border-[#253552] px-2.5 py-1.5 text-xs text-slate-200"
                  >
                    <option value="filtered_yoy_local">Median YoY Lokal</option>
                    <option value="filtered_ann_vol">Volatilitas Tahunan</option>
                    <option value="peak_monthly_median_yoy">Puncak Bulanan</option>
                    <option value="filtered_yoy_usd">Median YoY USD</option>
                  </select>
                </div>
              </div>

              {visibleCountries.length === 0 ? (
                <div className="py-10 text-center text-sm text-slate-400">
                  Tidak ada negara yang sesuai dengan kombinasi filter saat ini.
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="border-b border-[#1e2c44] text-slate-400 uppercase tracking-wider text-[11px]">
                        <th className="py-2.5 px-3">Negara</th>
                        <th className="py-2.5 px-3">Kurs</th>
                        <th className="py-2.5 px-3">Segmen Risiko</th>
                        <th className="py-2.5 px-3 text-right">Median YoY Lokal</th>
                        <th className="py-2.5 px-3 text-right">Median YoY USD</th>
                        <th className="py-2.5 px-3 text-right">Puncak Bulanan</th>
                        <th className="py-2.5 px-3 text-right">Volatilitas Thn</th>
                        <th className="py-2.5 px-3 text-right">% &gt;10% YoY</th>
                        <th className="py-2.5 px-3 text-right">Kurs YoY</th>
                        <th className="py-2.5 px-3 text-right">Pasar</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#1e2c44]/70">
                      {visibleCountries.map((c: CountryStat) => (
                        <tr
                          key={c.countryiso3}
                          onClick={() => setCountry(country === c.countryiso3 ? "ALL" : c.countryiso3)}
                          className="hover:bg-[#172235] cursor-pointer transition"
                        >
                          <td className="py-2.5 px-3 font-semibold text-white">{c.countryiso3}</td>
                          <td className="py-2.5 px-3 font-mono text-slate-300">{c.currency || "—"}</td>
                          <td className="py-2.5 px-3">
                            <SegmentBadge segment={c.risk_segment} />
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono tabular-nums text-sky-300 font-semibold">
                            {fmtPct(c.filtered_yoy_local)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono tabular-nums text-violet-300">
                            {fmtPct(c.filtered_yoy_usd)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono tabular-nums text-rose-300">
                            {fmtPct(c.peak_monthly_median_yoy)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono tabular-nums text-amber-300">
                            {fmtPct(c.filtered_ann_vol)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono tabular-nums text-slate-300">
                            {fmtPct(c.filtered_pct_above_10, 1)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono tabular-nums text-slate-300">
                            {fmtPct(c.ex_rate_median_yoy)}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono tabular-nums text-slate-400">
                            {fmtNum(c.markets)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {sortedCountries.length > 15 && (
                <div className="mt-4 flex items-center justify-between text-xs text-slate-400">
                  <span>
                    Menampilkan {visibleCountries.length} dari {sortedCountries.length} negara
                  </span>
                  <button
                    onClick={() => setShowAllCountries(!showAllCountries)}
                    className="px-3 py-1.5 rounded-lg bg-[#0d1320] border border-[#253552] text-sky-300 hover:bg-[#172235] transition"
                  >
                    {showAllCountries ? "Tampilkan 15 Teratas" : `Tampilkan Semua (${sortedCountries.length})`}
                  </button>
                </div>
              )}
            </section>

            {/* Section 6: Evidence-Backed Insights & Recommendations */}
            <section id="insights" className="grid grid-cols-1 xl:grid-cols-12 gap-5">
              <div className="xl:col-span-6 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5 space-y-3">
                <div className="flex items-center gap-2">
                  <Lightbulb className="h-5 w-5 text-sky-400" />
                  <h2 className="text-base font-semibold text-white">Temuan Utama Berbasis Bukti</h2>
                </div>
                <div className="space-y-2.5 text-xs leading-relaxed">
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="font-semibold text-sky-300 mb-1">
                      1. Depresiasi Kurs Melipatgandakan Guncangan Pangan Global
                    </div>
                    <p className="text-slate-300">
                      Selama puncak krisis 2022–2023, median inflasi YoY mata uang lokal mencapai 12,79% (puncak 19,12% pada
                      Agustus 2022), lebih dari dua kali lipat inflasi USD (5,61%; puncak 8,51% pada Mei 2022). Korelasi
                      inflasi pangan lokal dengan depresiasi kurs mencapai Spearman r = 0,71 (n = 1.297 negara-bulan),
                      jauh lebih kuat dibandingkan korelasi bahan bakar (r = 0,48).
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="font-semibold text-amber-300 mb-1">
                      2. Inflasi Mereda di 2024–2026, Tetapi Volatilitas Tetap Tinggi Secara Struktural
                    </div>
                    <p className="text-slate-300">
                      Median inflasi lokal turun dari 16,33% (2022) menjadi 3,27% (2025) dan 1,97% pada Q1 2026 (pasangan
                      setara Q1 2025: 5,10%). Namun, volatilitas tahunan seri pangan tetap bertahan di 28,62% pada 2024–2025
                      (di atas level pra-pandemi 25,61%), sementara inflasi USD Q1 2026 justru naik ke 3,48%.
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="font-semibold text-rose-300 mb-1">
                      3. Konsentrasi Krisis di 15 Negara Hiperinflasi & Ketimpangan Kategori Pangan
                    </div>
                    <p className="text-slate-300">
                      Sebanyak 50 dari 96 negara (52,1%) berada di segmen Risiko Tinggi atau Krisis (15 negara hiperinflasi
                      seperti SDN, SSD, ARG, SYR, IRN, ZWE, LBN). Pada level komoditas, sayur & buah paling volatil (83,9%),
                      sedangkan serealia & umbi menyumbang 37,3% dari total kejadian inflasi &gt;10% YoY.
                    </p>
                  </div>
                </div>
              </div>

              <div className="xl:col-span-6 rounded-2xl bg-[#111928] border border-[#1e2c44] p-5 space-y-3">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-5 w-5 text-emerald-400" />
                  <h2 className="text-base font-semibold text-white">Rekomendasi Strategis & Keterbatasan Data</h2>
                </div>
                <div className="space-y-2.5 text-xs leading-relaxed">
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="font-semibold text-emerald-300 mb-1">
                      1. Sistem Peringatan Dini Berbasis Kurs & Harga Grosir (Prioritas Tinggi)
                    </div>
                    <p className="text-slate-300">
                      Integrasikan pemantauan deviasi kurs USD/LCU dan harga Wholesale (yang memiliki volatilitas lebih tinggi
                      69,74% vs Retail 53,09% serta median spread +18,41%) sebagai indikator pendahulu (leading indicator)
                      intervensi cadangan pangan di 50 negara berisiko tinggi.
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="font-semibold text-emerald-300 mb-1">
                      2. Bantuan Pangan Terarah pada Serealia & Buffer Volatilitas Hortikultura
                    </div>
                    <p className="text-slate-300">
                      Fokuskan stabilisasi harga pokok (beras, gandum, jagung) untuk menahan beban inflasi massal, serta
                      perkuat rantai dingin dan logistik lokal untuk menekan fluktuasi musiman sayur & buah.
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#0d1320] border border-[#1e2c44] p-3.5">
                    <div className="font-semibold text-slate-200 mb-1">
                      Catatan Metodologi & Keterbatasan Data
                    </div>
                    <p className="text-slate-400">
                      Analisis bersifat asosiatif (bukan kausal). Tahun 2026 bersifat parsial (Jan–Mar 2026 aktif di 45–59 negara;
                      3.030 baris SYR bertanggal 2026-12-15 diisolasi). Sebanyak 5.415 baris (SOM, MDA) tidak memiliki konversi
                      USD namun tetap dihitung pada metrik lokal. Lonjakan log-return USD awal 2026 di SYR & IRN mencerminkan
                      penyesuaian kurs referensi, bukan semata lonjakan harga riil pasar.
                    </p>
                  </div>
                </div>
              </div>
            </section>
          </>
        ) : null}
      </main>
    </div>
  );
}
