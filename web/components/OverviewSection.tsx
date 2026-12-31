import {
  AlertTriangle,
  ArrowUpRight,
  CheckCircle2,
  Database,
  FileText,
  IndianRupee,
  Layers,
  Sparkles,
} from "lucide-react";
import type { AutoScopeSummary } from "@/lib/types";
import { formatInrFull, formatInrLakhs } from "@/lib/data";

interface OverviewSectionProps {
  data: AutoScopeSummary;
}

export function OverviewSection({ data }: OverviewSectionProps) {
  const { overview, meta, insights } = data;

  const kpis = [
    {
      label: "Unique Listings Analysed",
      value: overview.cleanRows.toLocaleString("en-IN"),
      sub: `From ${overview.rawRows.toLocaleString("en-IN")} raw rows (${overview.duplicatesRemoved.toLocaleString("en-IN")} dups removed)`,
      icon: Database,
      accent: "text-sky-400",
    },
    {
      label: "Normalized Car Brands",
      value: String(overview.uniqueBrands),
      sub: `${overview.topBrand} leads (${overview.topBrandSharePct}%) · Top 4 hold ${overview.top4SharePct}%`,
      icon: Layers,
      accent: "text-teal-400",
    },
    {
      label: "Median vs. Mean Price",
      value: formatInrLakhs(overview.medianPriceL),
      sub: `Mean ${formatInrLakhs(overview.meanPriceL)} (right-skewed luxury tail)`,
      icon: IndianRupee,
      accent: "text-emerald-400",
    },
    {
      label: "Price Span (INR)",
      value: `${formatInrFull(overview.minPriceInr)} – ${formatInrLakhs(overview.maxPriceL)}`,
      sub: `95th percentile: ${formatInrLakhs(overview.p95PriceL)} · ${overview.yearMin}–${overview.yearMax}`,
      icon: Sparkles,
      accent: "text-amber-400",
    },
  ];

  return (
    <section id="overview" className="relative border-b border-white/[0.08] bg-grid-pattern">
      <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-sky-500/[0.06] via-transparent to-[#07090d]" />
      <div className="relative mx-auto max-w-7xl px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
        {/* Hero Header */}
        <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-3xl">
            <div className="mb-3 inline-flex flex-wrap items-center gap-2 rounded-full border border-sky-400/20 bg-sky-500/[0.08] px-3 py-1 text-[11px] font-medium text-sky-300">
              <span>Indian Used-Car Market</span>
              <span className="text-sky-500/50">•</span>
              <span>CarDekho ({overview.yearMin}–{overview.yearMax})</span>
              <span className="text-sky-500/50">•</span>
              <span>Exploratory Data Analysis Only</span>
            </div>
            <h1 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl lg:text-[42px] lg:leading-[1.12]">
              {meta.projectTitle}
            </h1>
            <p className="mt-3 text-sm leading-relaxed text-zinc-400 sm:text-base">
              {meta.subtitle} All statistics, cleaned records, and visualizations are computed directly
              by the Python EDA engine with zero fabricated values and no machine-learning models.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <a
              href="#explorer"
              className="inline-flex items-center gap-1.5 rounded-lg bg-sky-500 px-4 py-2 text-xs font-semibold text-slate-950 transition hover:bg-sky-400"
            >
              Explore {overview.cleanRows.toLocaleString("en-IN")} Cars
              <ArrowUpRight className="h-3.5 w-3.5" />
            </a>
            <a
              href={meta.pdfPath}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 rounded-lg border border-white/15 bg-white/[0.04] px-4 py-2 text-xs font-medium text-zinc-100 transition hover:border-white/25 hover:bg-white/[0.08]"
            >
              <FileText className="h-3.5 w-3.5 text-sky-400" />
              Read 7-Page PDF Report
            </a>
          </div>
        </div>

        {/* KPI Cards */}
        <div className="mt-10 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {kpis.map((kpi) => {
            const Icon = kpi.icon;
            return (
              <div
                key={kpi.label}
                className="group rounded-xl border border-white/[0.08] bg-[#0d1117]/90 p-5 transition-colors hover:border-white/[0.16]"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">
                    {kpi.label}
                  </span>
                  <Icon className={`h-4 w-4 ${kpi.accent}`} />
                </div>
                <div className="mt-2.5 font-mono text-2xl font-semibold tracking-tight text-white tabular-nums">
                  {kpi.value}
                </div>
                <p className="mt-1.5 text-xs leading-relaxed text-zinc-400">{kpi.sub}</p>
              </div>
            );
          })}
        </div>

        {/* Cleaning Summary + Quick Findings Highlight Strip */}
        <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-12">
          <div className="rounded-xl border border-white/[0.08] bg-[#0d1117]/90 p-5 lg:col-span-5">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-zinc-300">
              <CheckCircle2 className="h-4 w-4 text-emerald-400" />
              Data Quality &amp; Cleaning Summary
            </div>
            <div className="mt-3.5 grid grid-cols-2 gap-3 text-xs">
              <div className="rounded-lg border border-white/[0.06] bg-white/[0.02] p-3">
                <div className="text-zinc-400">Before → After Shape</div>
                <div className="mt-1 font-mono text-sm font-semibold text-white tabular-nums">
                  {overview.rawRows.toLocaleString()} × {overview.rawCols} → {overview.cleanRows.toLocaleString()} × {overview.cleanCols}
                </div>
              </div>
              <div className="rounded-lg border border-white/[0.06] bg-white/[0.02] p-3">
                <div className="text-zinc-400">Exact Duplicates Dropped</div>
                <div className="mt-1 font-mono text-sm font-semibold text-amber-300 tabular-nums">
                  {overview.duplicatesRemoved.toLocaleString()} ({overview.duplicatesPct}%)
                </div>
              </div>
              <div className="rounded-lg border border-white/[0.06] bg-white/[0.02] p-3">
                <div className="text-zinc-400">NaN-Spec Rows Retained</div>
                <div className="mt-1 font-mono text-sm font-semibold text-sky-300 tabular-nums">
                  {overview.missingSpecRowsRetained.toLocaleString()} (no imputation)
                </div>
              </div>
              <div className="rounded-lg border border-white/[0.06] bg-white/[0.02] p-3">
                <div className="text-zinc-400">Unit Separation</div>
                <div className="mt-1 font-mono text-sm font-semibold text-zinc-100">
                  kmpl vs. km/kg
                </div>
              </div>
            </div>
            <p className="mt-3 flex items-start gap-2 text-[11px] leading-relaxed text-zinc-400">
              <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-400" />
              <span>
                Invalid zero mileage ({data.cleaning.invalidMileageZero}) and invalid max power (
                {data.cleaning.invalidPowerZero + data.cleaning.invalidPowerBlank}) values were masked
                to missing rather than blindly deleting valid listing records.
              </span>
            </p>
          </div>

          <div className="rounded-xl border border-white/[0.08] bg-[#0d1117]/90 p-5 lg:col-span-7">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-zinc-300">
                Verified Highlights ({insights.length} Python-Computed Insights)
              </span>
              <a
                href="#findings"
                className="text-xs font-medium text-sky-400 hover:text-sky-300"
              >
                View all {insights.length} →
              </a>
            </div>
            <div className="mt-3.5 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
              {insights.slice(0, 4).map((item) => (
                <div
                  key={item.id}
                  className="rounded-lg border border-white/[0.06] bg-white/[0.02] p-3"
                >
                  <div className="text-xs font-semibold text-white">{item.title}</div>
                  <p className="mt-1 line-clamp-3 text-[11px] leading-relaxed text-zinc-400">
                    {item.body}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
