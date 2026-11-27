# Portfolio Project Data — Global Food Price Inflation and Volatility Analysis

- **Category:** `data-analysis` (`Data Analytics`)
- **Accent Color:** `emerald`
- **Target Assets Folder:** `public/images/projects/global_food_price_inflation/`
- **Required Local Images:** `banner.webp`, `slide01.webp` .. `slide15.webp`

## TypeScript Data (`ProjectCaseStudy`)

```typescript
{
  "id": "global-food-price-inflation-and-volatility-analysis",
  "code": "PRO-99 // DA-25",
  "title": "Global Food Price Inflation and Volatility Analysis",
  "category": "data-analysis",
  "categoryLabel": "Data Analytics",
  "year": "2026",
  "status": "Completed",
  "accentColor": "emerald",
  "repoUrl": "https://github.com/weztcy/Global-Food-Price-Inflation-and-Volatility-Analysis",
  "license": "MIT License",
  "banner": "/images/projects/global_food_price_inflation/banner.webp",
  "summary": "Matched-series analysis of 3.67M WFP food price records across 96 countries, uncovering FX multipliers, sticky volatility, and 50 high-risk markets.",
  "projectDescription": "Analyzed 3.67M World Food Programme food price records (2015-2026) across 96 countries and 4,629 markets using a 216,310-row homogeneous monthly panel, non-parametric tests, and an interactive dashboard to separate currency-driven inflation from global USD price shocks.",
  "architectureSummary": "Annual WFP CSVs -> Python Profiling & Parquet Cleaning -> Homogeneous Monthly Panel -> Non-Parametric Tests & FastAPI -> Next.js Executive Dashboard",
  "techStack": [
    "Python",
    "Pandas",
    "NumPy",
    "SciPy",
    "PyArrow",
    "Parquet",
    "FastAPI",
    "Uvicorn",
    "Next.js",
    "React",
    "TypeScript",
    "Recharts",
    "Tailwind CSS"
  ],
  "telemetryMatrix": {
    "projectType": "Python Analytics & Interactive Dashboard",
    "targetPlatform": "Web Executive Dashboard & Slide Deck",
    "primaryDomain": "Global Food Security & Macro Economics",
    "architecturePipeline": "CSV -> Parquet Panel -> FastAPI -> Next.js",
    "testingAndAudit": "Verified",
    "projectStatus": "Completed",
    "projectYear": "2026"
  },
  "dataAnalyticsProjectInfo": {
    "projectType": "Macro Food Inflation & Volatility Study",
    "developmentStatus": "Completed",
    "analysisYear": "2026",
    "dataDomain": "Global Food Security & Commodity Markets",
    "projectCategory": "Data Analytics"
  },
  "dataAnalyticsBusinessContext": "Global food affordability faced cascading shocks across 2020-2026 from pandemic disruptions, supply-chain bottlenecks, and currency depreciation. Monitoring USD prices alone masks domestic inflation and persistent monthly volatility, creating blind spots for targeted food assistance.",
  "dataAnalyticsAnalyticalObjectives": [
    {
      "title": "Dual-Currency Inflation Trajectory",
      "description": "Measure global food inflation trends in both local currency and USD across 2016-2026 using matched homogeneous series to eliminate market-composition bias.",
      "targetMetric": "Median YoY Inflation (%)"
    },
    {
      "title": "Regime-Level Volatility Persistence",
      "description": "Quantify whether monthly price instability subsided alongside post-2023 nominal disinflation compared against the 2015-2019 pre-pandemic baseline.",
      "targetMetric": "Annualized Volatility (%)"
    },
    {
      "title": "Country Risk Tier Segmentation",
      "description": "Classify all 96 monitored countries into inflation-volatility risk quadrants to isolate hyperinflation crises and systemic vulnerability.",
      "targetMetric": "High-Risk & Crisis Countries"
    },
    {
      "title": "Category & Channel Vulnerability",
      "description": "Compare inflation prevalence and volatility across 7 food categories and quantify the price spread and lead volatility between Retail and Wholesale markets.",
      "targetMetric": "Retail-Wholesale Spread (%)"
    },
    {
      "title": "Macro Driver Association & Partial 2026 Control",
      "description": "Evaluate Spearman correlations with exchange-rate depreciation and fuel costs while performing an unbiased Q1 2026 versus Q1 2025 matched comparison.",
      "targetMetric": "Spearman Rank Correlation"
    }
  ],
  "dataAnalyticsDatasetOverview": {
    "dataSource": "World Food Programme (WFP) Global Food Prices Database",
    "dataPeriod": "2015-01-15 to 2026-05-15 (Full Years 2015-2025, Partial Q1-Q2 2026)",
    "recordsCount": "3,668,967 Records",
    "variablesCount": "17 Raw Columns (26 Panel Variables)",
    "description": "Twelve schema-identical annual CSV partitions spanning 96 countries, 4,629 markets, 872 commodities (773 food across 7 categories plus non-food macro series), and 2 market channels (94.0% Retail, 6.0% Wholesale), transformed into 216,310 monthly country-commodity panel rows."
  },
  "dataAnalyticsDataPreparation": [
    {
      "step": "01",
      "title": "Text Normalization & Uniqueness Verification",
      "description": "Stripped surrounding whitespace across 10 string columns, correcting 4,555 commodity labels while confirming zero exact or composite-key duplicates across all 3,668,967 rows.",
      "badge": "Zero Duplicates"
    },
    {
      "step": "02",
      "title": "Non-Destructive Missing & Anomaly Flagging",
      "description": "Labeled 15,538 national-average rows without fabricating coordinates, retained 5,415 missing-USD rows (SOM, MDA) for local analysis, and isolated 3,030 anomalous 2026-12-15 SYR rows.",
      "badge": "100% Retention"
    },
    {
      "step": "03",
      "title": "Regex Metric Unit Standardization",
      "description": "Converted 3,167,762 of 3,349,944 food records (94.56%) into standard 1 KG or 1 L equivalents while tagging non-convertible packages as OTHER.",
      "badge": "94.56% Standardized"
    },
    {
      "step": "04",
      "title": "Homogeneous Panel & Exact Lag Self-Joins",
      "description": "Aggregated market prices by median into 216,310 series-month rows and joined exact 12-month and 1-month lags using integer month indices to produce 171,797 local YoY observations.",
      "badge": "Matched Series"
    }
  ],
  "analyticalMethodology": {
    "summary": "Because hyperinflation episodes severely skew arithmetic means, the analytical pipeline pairs homogeneous series medians and interquartile ranges with annualized log-return volatility, Kruskal-Wallis and Mann-Whitney U tests, and Spearman rank correlations.",
    "methods": [
      {
        "name": "Matched-Series YoY & Chained Price Index",
        "description": "Calculates exact 12-month YoY rates on homogeneous country-commodity-channel-unit-currency keys and chains monthly median log returns from a Jan 2016 = 100 baseline.",
        "badge": "Time Series"
      },
      {
        "name": "Within-Series Annualized Volatility",
        "description": "Computes SD(ln(Pt / Pt-1)) * sqrt(12) * 100 per homogeneous series and summarizes via median to prevent commodity heterogeneity or currency re-pegs from distorting global volatility.",
        "badge": "Risk Metric"
      },
      {
        "name": "Non-Parametric Hypothesis Testing",
        "description": "Applies Kruskal-Wallis H-tests across 5 time regimes and Mann-Whitney U-tests for shock-versus-baseline and Retail-versus-Wholesale distribution comparisons.",
        "badge": "Statistical Test"
      },
      {
        "name": "Macro Association & Robustness Checks",
        "description": "Measures Spearman rank correlations and [-50%, +200%] winsorized Pearson coefficients pairing food inflation with Exchange rate and Fuel YoY series.",
        "badge": "Correlation"
      }
    ]
  },
  "analysisWorkflow": {
    "summary": "A structured ten-stage analytical workflow transforms 12 raw WFP CSV partitions into validated Parquet panels, statistical hypothesis tests, a FastAPI-backed Next.js executive dashboard, and an actionable 15-slide presentation deck for decision-makers.",
    "steps": [
      {
        "stepNumber": "01",
        "phase": "Business Understanding",
        "title": "Problem Framing & KPI Specification",
        "description": "Defined 5 analytical questions, dual-currency YoY KPIs, matched Q1 2026 guardrails, and success criteria."
      },
      {
        "stepNumber": "02",
        "phase": "Data Profiling",
        "title": "Multi-File Audit & Outlier Verification",
        "description": "Profiled 3,668,967 rows across 12 CSVs, verifying zero duplicates and domain validity of bulk-unit outliers."
      },
      {
        "stepNumber": "03",
        "phase": "Data Cleaning & ETL",
        "title": "Flagging, Unit Standardization & Panel Build",
        "description": "Standardized 94.56% of food units to KG/L, isolated SYR 2026-12-15 anomalies, and generated 216,310 panel rows."
      },
      {
        "stepNumber": "04",
        "phase": "Statistical Analysis",
        "title": "Regime Tests, Segmentation & Macro Drivers",
        "description": "Executed Kruskal-Wallis, Mann-Whitney U, and Spearman tests, segmenting 96 countries into 4 risk tiers."
      },
      {
        "stepNumber": "05",
        "phase": "Visualization & Delivery",
        "title": "Interactive Dashboard & Executive Deck",
        "description": "Built a FastAPI + Next.js dark-mode dashboard, exported full-page PNGs, and delivered a 15-slide PDF/PPTX presentation."
      }
    ]
  },
  "dataAnalyticsPresentationSlides": [
    {
      "slideNumber": 1,
      "title": "Interactive Executive Dashboard Viewport",
      "imageUrl": "/images/projects/global_food_price_inflation/slide01.webp"
    },
    {
      "slideNumber": 2,
      "title": "Executive Summary: Four Strategic Signals for 2026",
      "imageUrl": "/images/projects/global_food_price_inflation/slide02.webp"
    },
    {
      "slideNumber": 3,
      "title": "Business Context & Analytical Problem Statement",
      "imageUrl": "/images/projects/global_food_price_inflation/slide03.webp"
    },
    {
      "slideNumber": 4,
      "title": "Business Objectives & Five Analytical Questions",
      "imageUrl": "/images/projects/global_food_price_inflation/slide04.webp"
    },
    {
      "slideNumber": 5,
      "title": "Dataset Overview & Coverage Architecture",
      "imageUrl": "/images/projects/global_food_price_inflation/slide05.webp"
    },
    {
      "slideNumber": 6,
      "title": "Data Quality Audit & Preparation Pipeline",
      "imageUrl": "/images/projects/global_food_price_inflation/slide06.webp"
    },
    {
      "slideNumber": 7,
      "title": "Analytical Methodology & Statistical Framework",
      "imageUrl": "/images/projects/global_food_price_inflation/slide07.webp"
    },
    {
      "slideNumber": 8,
      "title": "Overall Performance & Five Time Regimes (2015-2026)",
      "imageUrl": "/images/projects/global_food_price_inflation/slide08.webp"
    },
    {
      "slideNumber": 9,
      "title": "Key Finding I: Exchange-Rate Multiplier & 3-Month Lag",
      "imageUrl": "/images/projects/global_food_price_inflation/slide09.webp"
    },
    {
      "slideNumber": 10,
      "title": "Key Finding II: Disinflation vs. Sticky Structural Volatility",
      "imageUrl": "/images/projects/global_food_price_inflation/slide10.webp"
    },
    {
      "slideNumber": 11,
      "title": "Key Finding III: Country Risk Tiers, Categories & Channels",
      "imageUrl": "/images/projects/global_food_price_inflation/slide11.webp"
    },
    {
      "slideNumber": 12,
      "title": "Business Insights & Strategic Policy Implications",
      "imageUrl": "/images/projects/global_food_price_inflation/slide12.webp"
    },
    {
      "slideNumber": 13,
      "title": "Business Recommendations & Phased Action Roadmap",
      "imageUrl": "/images/projects/global_food_price_inflation/slide13.webp"
    },
    {
      "slideNumber": 14,
      "title": "Conclusion & Immediate Next Steps",
      "imageUrl": "/images/projects/global_food_price_inflation/slide14.webp"
    },
    {
      "slideNumber": 15,
      "title": "Appendix: Technical Guardrails & Audit References",
      "imageUrl": "/images/projects/global_food_price_inflation/slide15.webp"
    }
  ],
  "dataAnalyticsKeyFindings": [
    {
      "metricValue": "+12.79%",
      "metricLabel": "2022-23 Local YoY",
      "title": "Local Currency Inflation More Than Doubled USD Inflation",
      "description": "During the 2022-2023 food and energy shock, median local YoY inflation hit 12.79% versus 5.61% in USD, with global monthly local inflation peaking at 19.12% in August 2022—three months after the May 2022 USD peak (8.51%).",
      "impactTag": "Currency Divergence"
    },
    {
      "metricValue": "0.71",
      "metricLabel": "FX Spearman Rho",
      "title": "Exchange-Rate Depreciation Strongly Drives Domestic Food Prices",
      "description": "Across 1,297 country-month pairs, local food inflation exhibits a strong Spearman rank correlation with USD/LCU depreciation (r = 0.7088, p < 0.0001), outpacing the association with local fuel prices (r = 0.4847).",
      "impactTag": "Macro Driver"
    },
    {
      "metricValue": "28.62%",
      "metricLabel": "Post-Peak Volatility",
      "title": "Disinflation in 2024-2026 Conceals Sticky Monthly Volatility",
      "description": "While matched Q1 local YoY dropped from 5.10% (Q1 2025) to 1.97% (Q1 2026), annualized series volatility stayed at 28.62% in 2024-2025 (above the 25.61% pre-pandemic level) and Q1 2026 USD inflation rose to 3.48%.",
      "impactTag": "Sticky Volatility"
    },
    {
      "metricValue": "50/96",
      "metricLabel": "High-Risk Countries",
      "title": "Risk Is Heavily Concentrated in Crisis & High-Volatility Tiers",
      "description": "Fifty of 96 monitored nations fall into Hyperinflation/Crisis (15 countries, 19.37% group median YoY) or High Inflation & Volatility (35 countries, 41.03% volatility), led by SDN (97.32%), SSD (57.78%), ARG (46.31%), SYR (43.50%), and IRN (37.10%).",
      "impactTag": "Geographic Risk"
    },
    {
      "metricValue": "37.26%",
      "metricLabel": "Cereals >10% Share",
      "title": "Cereals Dominate Inflation Breadth While Produce Leads Volatility",
      "description": "Present in all 96 countries, cereals and tubers account for 37.26% of all >10% YoY episodes globally despite a 4.75% median YoY, whereas vegetables and fruits record the highest inflation (6.25%) and volatility (83.90%).",
      "impactTag": "Category Asymmetry"
    },
    {
      "metricValue": "+18.41%",
      "metricLabel": "Retail-Wholesale Spread",
      "title": "Wholesale Markets Exhibit Sharper Volatility Than Retail",
      "description": "Across 4,354 matched pairs in 17 countries, Retail trades at a +18.41% median markup over Wholesale, while Wholesale prices swing more sharply (69.74% vs. 53.09% annualized volatility), serving as an upstream stress signal.",
      "impactTag": "Market Structure"
    }
  ],
  "recommendationsAndConclusion": {
    "recommendations": [
      {
        "title": "Activate FX and Wholesale Early-Warning Triggers",
        "action": "Configure monthly monitoring alerts whenever USD/LCU depreciation exceeds 15% YoY or Wholesale food inflation exceeds 10% YoY in the 50 elevated-risk countries to act ahead of the 3-month retail transmission lag.",
        "priority": "HIGH"
      },
      {
        "title": "Prioritize Cereal Stabilization & Indexed Cash Transfers",
        "action": "Target grain buffer releases toward cereals and tubers (37.26% share of >10% inflation events) and index cash assistance values to local food baskets in the 15 hyperinflation crisis countries.",
        "priority": "HIGH"
      },
      {
        "title": "Strengthen Perishable Cold-Chain & Local Storage",
        "action": "Invest in regional storage and cold-chain logistics for vegetables and fruits (83.90% volatility) and pulses and nuts (56.09% volatility) to dampen seasonal price swings.",
        "priority": "MEDIUM"
      },
      {
        "title": "Restore 2026 Reporting Coverage & Flag Official FX Re-Pegs",
        "action": "Audit reporting drops from 71 countries in 2025 to 59 in Jan 2026 and 13 in Apr 2026, and separate official USD re-peg jumps (SYR, IRN) from genuine market price shocks.",
        "priority": "STRATEGIC"
      }
    ],
    "conclusion": "Post-2023 disinflation lowered global median local food inflation to 3.27% in 2025 and 1.97% in matched Q1 2026, yet annualized volatility remains above pre-pandemic levels and 50 nations stay high risk. Combining currency and wholesale early-warning triggers with staple buffers protects households."
  },
  "dataAnalyticsSupportingFiles": [
    {
      "name": "01_data_profiling.py",
      "format": "PY"
    },
    {
      "name": "02_clean_and_transform.py",
      "format": "PY"
    },
    {
      "name": "03_eda_and_analysis.py",
      "format": "PY"
    },
    {
      "name": "test_analytics.py",
      "format": "PY"
    },
    {
      "name": "wfp_food_prices_cleaned.parquet",
      "format": "PARQUET"
    },
    {
      "name": "wfp_series_monthly_panel.parquet",
      "format": "PARQUET"
    },
    {
      "name": "analytics_summary.json",
      "format": "JSON"
    },
    {
      "name": "dashboard_data.json",
      "format": "JSON"
    },
    {
      "name": "main.py",
      "format": "PY"
    },
    {
      "name": "DashboardApp.tsx",
      "format": "TSX"
    },
    {
      "name": "Global Food Price Analysis.pptx",
      "format": "PPTX"
    },
    {
      "name": "Global Food Price Analysis.pdf",
      "format": "PDF"
    },
    {
      "name": "01. Business Understanding.md - 10. Data Analysis Presentation.md",
      "format": "MD"
    }
  ]
}
```
