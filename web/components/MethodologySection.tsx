"use client";

import { useState } from "react";
import { ShieldCheck } from "lucide-react";
import type { AutoScopeSummary } from "@/lib/types";

interface MethodologySectionProps {
  data: AutoScopeSummary;
}

type MethodTab = "cleaning" | "stats" | "outliers" | "limitations";

export function MethodologySection({ data }: MethodologySectionProps) {
  const [tab, setTab] = useState<MethodTab>("cleaning");
  const { meta, overview, cleaning, descriptiveStats } = data;

  const tabs: Array<{ id: MethodTab; label: string }> = [
    { id: "cleaning", label: "Cleaning & Missing Audit" },
    { id: "stats", label: "Descriptive Statistics" },
    { id: "outliers", label: "Outliers & Anomalies" },
    { id: "limitations", label: "Techniques & Limitations" },
  ];

  return (
    <section id="methodology" className="border-b border-white/[0.08] py-14 sm:py-16">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-sky-400">
              <ShieldCheck className="h-3.5 w-3.5" />
              Methodology &amp; Data Quality
            </div>
            <h2 className="mt-1 text-2xl font-semibold tracking-tight text-white">
              Auditable Cleaning, Statistics &amp; Scope Boundaries
            </h2>
          </div>

          <div className="inline-flex flex-wrap gap-1 rounded-lg border border-white/10 bg-[#0d1117] p-1">
            {tabs.map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id)}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                  tab === t.id
                    ? "bg-sky-500/20 text-sky-300"
                    : "text-zinc-400 hover:bg-white/[0.04] hover:text-zinc-200"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-6 rounded-xl border border-white/[0.08] bg-[#0d1117] p-5">
          {tab === "cleaning" && (
            <div className="space-y-6">
              <div>
                <h3 className="text-sm font-semibold text-white">Cleaning Decisions Log</h3>
                <p className="mt-1 text-xs text-zinc-400">
                  Raw shape {overview.rawRows.toLocaleString()} × {overview.rawCols} → Cleaned shape{" "}
                  {overview.cleanRows.toLocaleString()} × {overview.cleanCols}. Raw DataFrame is preserved unmodified.
                </p>
                <div className="mt-3 overflow-x-auto">
                  <table className="w-full border-collapse text-left text-xs">
                    <thead>
                      <tr className="border-b border-white/[0.08] text-[11px] uppercase tracking-wider text-zinc-400">
                        <th className="py-2 pr-4">Step</th>
                        <th className="py-2 pr-4">Records Affected</th>
                        <th className="py-2">Analytical Rationale</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.05]">
                      {cleaning.cleaningLog.map((row) => (
                        <tr key={row.step}>
                          <td className="py-2.5 pr-4 font-medium text-white">{row.step}</td>
                          <td className="py-2.5 pr-4 font-mono text-sky-300">{row.impact}</td>
                          <td className="py-2.5 text-zinc-300">{row.rationale}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold text-white">Column-Level Missing Value Audit</h3>
                <div className="mt-3 overflow-x-auto">
                  <table className="w-full border-collapse text-left text-xs">
                    <thead>
                      <tr className="border-b border-white/[0.08] text-[11px] uppercase tracking-wider text-zinc-400">
                        <th className="py-2 pr-3">Column</th>
                        <th className="py-2 pr-3 text-right">Raw Missing</th>
                        <th className="py-2 pr-3 text-right">Post-Dedup</th>
                        <th className="py-2 pr-3">Issues Found</th>
                        <th className="py-2">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.05]">
                      {cleaning.missingAudit.map((r) => (
                        <tr key={r.column}>
                          <td className="py-2 pr-3 font-mono font-medium text-zinc-100">{r.column}</td>
                          <td className="py-2 pr-3 text-right font-mono text-zinc-300 tabular-nums">
                            {r.rawMissing.toLocaleString()} ({r.rawPct}%)
                          </td>
                          <td className="py-2 pr-3 text-right font-mono text-zinc-300 tabular-nums">
                            {r.dedupMissing.toLocaleString()} ({r.dedupPct}%)
                          </td>
                          <td className="py-2 pr-3 text-zinc-400">{r.issues}</td>
                          <td className="py-2 text-sky-300">{r.action}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {tab === "stats" && (
            <div className="space-y-4">
              <h3 className="text-sm font-semibold text-white">
                Numerical Descriptive Statistics (Pairwise Non-Null n)
              </h3>
              <div className="overflow-x-auto">
                <table className="w-full border-collapse text-left text-xs">
                  <thead>
                    <tr className="border-b border-white/[0.08] text-[11px] uppercase tracking-wider text-zinc-400">
                      <th className="py-2 pr-3">Feature</th>
                      <th className="py-2 pr-3 text-right">n</th>
                      <th className="py-2 pr-3 text-right">Mean</th>
                      <th className="py-2 pr-3 text-right">Median</th>
                      <th className="py-2 pr-3 text-right">Std</th>
                      <th className="py-2 pr-3 text-right">Min</th>
                      <th className="py-2 pr-3 text-right">Q1</th>
                      <th className="py-2 pr-3 text-right">Q3</th>
                      <th className="py-2 pr-3 text-right">IQR</th>
                      <th className="py-2 pr-3 text-right">Max</th>
                      <th className="py-2 text-right">Skew</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/[0.05] font-mono tabular-nums">
                    {descriptiveStats.numerical.map((r) => (
                      <tr key={r.column}>
                        <td className="py-2 pr-3 font-sans font-medium text-white">{r.feature}</td>
                        <td className="py-2 pr-3 text-right text-zinc-300">{r.count.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-zinc-300">{r.mean.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-sky-300">{r.median.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-zinc-400">{r.std.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-zinc-400">{r.min.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-zinc-300">{r.q1.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-zinc-300">{r.q3.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-zinc-300">{r.iqr.toLocaleString()}</td>
                        <td className="py-2 pr-3 text-right text-zinc-200">{r.max.toLocaleString()}</td>
                        <td className="py-2 text-right text-amber-300">{r.skewness}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="text-xs text-zinc-400">
                *CNG/LPG mileage (<span className="font-mono text-zinc-200">km/kg</span>) kept separate from{" "}
                <span className="font-mono text-zinc-200">kmpl</span>: n={descriptiveStats.mileageKmkg.count}{" "}
                (CNG: {descriptiveStats.mileageKmkg.cng_count}, LPG: {descriptiveStats.mileageKmkg.lpg_count}), mean{" "}
                {descriptiveStats.mileageKmkg.mean} km/kg, median {descriptiveStats.mileageKmkg.median} km/kg.
              </p>
            </div>
          )}

          {tab === "outliers" && (
            <div className="space-y-6">
              <div>
                <h3 className="text-sm font-semibold text-white">1.5 × IQR Fence Audit</h3>
                <div className="mt-3 overflow-x-auto">
                  <table className="w-full border-collapse text-left text-xs">
                    <thead>
                      <tr className="border-b border-white/[0.08] text-[11px] uppercase tracking-wider text-zinc-400">
                        <th className="py-2 pr-3">Feature</th>
                        <th className="py-2 pr-3 text-right">Lower Fence</th>
                        <th className="py-2 pr-3 text-right">Upper Fence</th>
                        <th className="py-2 pr-3 text-right">Low</th>
                        <th className="py-2 pr-3 text-right">High</th>
                        <th className="py-2 text-right">Flagged %</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.05] font-mono tabular-nums">
                      {descriptiveStats.outlierSummary.map((r) => (
                        <tr key={r.feature}>
                          <td className="py-2 pr-3 font-sans font-medium text-white">{r.feature}</td>
                          <td className="py-2 pr-3 text-right text-zinc-400">{r.lowerFence.toLocaleString()}</td>
                          <td className="py-2 pr-3 text-right text-zinc-300">{r.upperFence.toLocaleString()}</td>
                          <td className="py-2 pr-3 text-right text-zinc-300">{r.lowOutliers.toLocaleString()}</td>
                          <td className="py-2 pr-3 text-right text-amber-300">{r.highOutliers.toLocaleString()}</td>
                          <td className="py-2 text-right text-sky-300">{r.totalPct}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold text-white">Notable Extremes Audited (Retained, Not Blindly Deleted)</h3>
                <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                  {cleaning.flaggedAnomalies.map((a) => (
                    <div key={a.category} className="rounded-lg border border-white/[0.06] bg-white/[0.02] p-3 text-xs">
                      <div className="text-[11px] font-semibold uppercase tracking-wider text-amber-300">
                        {a.category}
                      </div>
                      <div className="mt-1 font-medium text-white">
                        {a.vehicleName} ({a.year})
                      </div>
                      <div className="mt-1 font-mono text-[11px] text-sky-300">{a.observedValue}</div>
                      <div className="mt-1 text-[11px] text-zinc-400">{a.assessment}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {tab === "limitations" && (
            <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
              <div className="space-y-3 text-xs leading-relaxed text-zinc-300">
                <h3 className="text-sm font-semibold text-white">Dataset Provenance &amp; Techniques</h3>
                <p>
                  <strong className="text-white">Source:</strong> {meta.datasetName}, originally compiled by{" "}
                  {meta.originalSource} under {meta.license}. Accessed {meta.accessDateUtc}.
                </p>
                <p>
                  <strong className="text-white">Statistical Methods:</strong> Univariate distribution analysis
                  (mean, median, IQR, skewness), bivariate group comparisons across fuel/transmission/owner/age
                  cohorts, multivariate cross-tabulation, Pearson linear and Spearman rank correlations, and
                  1.5×IQR fence outlier auditing.
                </p>
                <p>
                  <strong className="text-white">Snapshot Anchor:</strong> Vehicle age is anchored to the
                  dataset&apos;s maximum year ({meta.referenceYear}) rather than 2026 so ages stay synchronized
                  with {meta.referenceYear}-era INR asking prices.
                </p>
              </div>
              <div className="space-y-2 text-xs leading-relaxed text-zinc-300">
                <h3 className="text-sm font-semibold text-white">Key Dataset Limitations</h3>
                <ul className="list-disc space-y-1.5 pl-4 text-zinc-400">
                  <li>Snapshot vintage (max year 2020) predates recent EV adoption and post-2020 price inflation.</li>
                  <li>No geographic city/state attribute to separate metro vs. tier-2 regional pricing or road taxes.</li>
                  <li>Listed asking prices rather than final negotiated transaction amounts.</li>
                  <li>No accident history, service records, insurance validity, or trim-level standardization.</li>
                  <li>Small sample counts for CNG (n=56), LPG (n=38), Test Drive Car (n=5), and niche luxury brands.</li>
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
