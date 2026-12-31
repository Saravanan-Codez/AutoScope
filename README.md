# AutoScope — Exploratory Data Analysis of the Indian Used-Car Market

[![Python EDA](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](analysis/Saravanan_Cars_EDA_Project.py)
[![Next.js](https://img.shields.io/badge/Next.js-15%20App%20Router-000000?logo=nextdotjs)](web/package.json)
[![TypeScript](https://img.shields.io/badge/TypeScript-Strict-3178C6?logo=typescript&logoColor=white)](web/tsconfig.json)
[![EDA Only](https://img.shields.io/badge/Scope-EDA--Only%20(No%20ML)-0ea5e9)](#overview)

**Discovering Trends, Pricing Patterns, Vehicle Characteristics, and Data Quality Through Exploratory Data Analysis.**

AutoScope combines a reproducible Python EDA & ReportLab PDF reporting engine with an interactive dark-first Next.js analytics dashboard deployable on Vercel. Every metric, chart, and insight displayed in the web application is exported directly from the authoritative Python pipeline—with zero fabricated values and zero machine-learning models.

- **GitHub Repository:** [https://github.com/Saravanan-Codez/AutoScope](https://github.com/Saravanan-Codez/AutoScope)
- **Live Vercel Dashboard:** [https://auto-scope-south.vercel.app/](https://auto-scope-south.vercel.app/)
- **Academic PDF Report:** [`reports/Saravanan_Cars_EDA_Report.pdf`](reports/Saravanan_Cars_EDA_Report.pdf)
- **Author & Batch:** Saravanan S · November 2026

---

## Key Features

- **Authoritative Python EDA Engine ([`analysis/Saravanan_Cars_EDA_Project.py`](analysis/Saravanan_Cars_EDA_Project.py)):**
  - Interactive terminal CLI (`AUTOSCOPE v1.0`) and non-interactive automated mode (`--run-all`).
  - Audited data-quality pipeline: exact duplicate removal (`1,202` rows / `14.79%`), unit separation (`kmpl` vs. `km/kg`), invalid zero masking, multi-word brand normalization, and transparent retention of missing-spec rows without artificial imputation.
  - Univariate, bivariate, multivariate, `1.5×IQR` outlier audit, 7 Matplotlib/Seaborn charts across 6 chart types, 8 evidence-based insights, and a 7-page academic PDF report.
  - Structured JSON export (`--export-json`) generating `web/lib/generated/autoscope-summary.json` and `web/public/data/records.json`.
- **Interactive Web Dashboard (`web/`):**
  - **Overview:** Market KPIs, cleaning summary, and top verified insights.
  - **Visual Analytics:** 8 interactive Recharts & heatmap visualizations (Price distribution linear/log toggle, Top 15 brands, Fuel & Transmission splits, Age depreciation curve/cohorts, Km driven & Mileage vs. Price, Top brands by Median/Mean price, Pearson/Spearman correlation heatmap).
  - **Dataset Explorer:** Searchable, multi-facet filterable, sortable, paginated table across all `6,926` cleaned records with explicit `N/A` missing-spec badges and `Outlier` odometer flags.
  - **Methodology & About:** Auditable cleaning log, missing-value audit, descriptive stats, IQR outlier fences, and limitations.

---

## Repository Structure

```text
AutoScope/
├── analysis/
│   └── Saravanan_Cars_EDA_Project.py   # Complete Python EDA, CLI, PDF & JSON exporter
├── reports/
│   └── Saravanan_Cars_EDA_Report.pdf   # Generated 7-page ReportLab academic report
├── web/
│   ├── app/                            # Next.js App Router pages & layout
│   ├── components/                     # Overview, Visual Analytics, Explorer, Methodology
│   ├── lib/                            # TypeScript types & generated EDA JSON data
│   ├── public/                         # Static records.json & served PDF copy
│   └── package.json
├── data/
│   └── README.md                       # Dataset provenance, schema & ODbL license notes
├── LICENSE
└── .gitignore
```

---

## Dataset Source & Attribution

- **Dataset:** *Vehicle Dataset from CarDekho* (`Car details v3.csv`)
- **Original Compiler:** Nehal Birla on [Kaggle](https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho)
- **License:** Database: Open Database License (ODbL)
- **Public Mirror:** `https://raw.githubusercontent.com/Rishabh-Gup12/Car-price-Prediction/main/Car%20details%20v3.csv`
- **Currency:** Confirmed raw Indian Rupees (`INR` / `₹`; `1 Lakh = ₹1,00,000`).
- **Dimensions:** `8,128 × 13` raw → **`6,926 × 22`** after deduplication and feature engineering (`2020` snapshot anchor).

See [`data/README.md`](data/README.md) for the complete attribute dictionary. Raw CSV files are intentionally excluded from Git and cached in the OS temp directory on run.

---

## Quick Start & Reproducibility

### 1. Run Python EDA, Regenerate PDF & Export Web JSON

```bash
pip install pandas numpy matplotlib seaborn reportlab

# Interactive terminal CLI
python analysis/Saravanan_Cars_EDA_Project.py

# Non-interactive full pipeline + PDF + dashboard JSON export
python analysis/Saravanan_Cars_EDA_Project.py --run-all --export-json
```

### 2. Run the Next.js Dashboard Locally

```bash
cd web
npm install
npm run dev
```

Open `http://localhost:3000`.

### 3. Production Checks

```bash
cd web
npm run typecheck
npm run lint
npm run build
```

---

## Deploying to Vercel

No Python runtime or environment variables are required on Vercel—all dashboard data is pre-generated into static JSON under `web/`.

1. Push this repository to GitHub (`https://github.com/Saravanan-Codez/AutoScope`).
2. Import the repository in [Vercel](https://vercel.com/new).
3. Set **Root Directory** to `web`.
4. Keep the default Next.js build settings (`npm run build`) and click **Deploy**.
