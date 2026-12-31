"use client";

import { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import { Activity } from "lucide-react";
import type { AutoScopeSummary } from "@/lib/types";

interface VisualAnalyticsSectionProps {
  data: AutoScopeSummary;
}

const CARD_CLASS =
  "flex flex-col rounded-xl border border-white/[0.08] bg-[#0d1117] p-5 transition-colors hover:border-white/[0.14]";

const AXIS_TICK = { fill: "#94a3b8", fontSize: 11 };

function ChartObservation({ text }: { text: string }) {
  return (
    <div className="mt-4 rounded-lg border-l-2 border-sky-400/70 bg-white/[0.025] px-3.5 py-2.5 text-xs leading-relaxed text-zinc-300">
      <span className="font-semibold text-sky-300">Observation: </span>
      {text}
    </div>
  );
}

function CustomTooltip({
  active,
  payload,
  label,
  formatter,
}: {
  active?: boolean;
  payload?: Array<{ name?: string; value?: number | string; payload?: Record<string, unknown> }>;
  label?: string | number;
  formatter?: (entry: { name?: string; value?: number | string; payload?: Record<string, unknown> }) => string;
}) {
  if (!active || !payload || payload.length === 0) return null;
  return (
    <div className="rounded-lg border border-white/15 bg-[#0a0e14]/95 px-3 py-2 text-xs shadow-xl backdrop-blur-md">
      {label !== undefined && label !== "" && (
        <div className="mb-1 font-semibold text-white">{String(label)}</div>
      )}
      <div className="space-y-0.5 text-zinc-300">
        {payload.map((entry, idx) => (
          <div key={idx} className="font-mono text-[11px] tabular-nums">
            {formatter ? formatter(entry) : `${entry.name}: ${entry.value}`}
          </div>
        ))}
      </div>
    </div>
  );
}

function heatColor(r: number): string {
  // Diverging palette centered at 0: crimson (-1) -> neutral (#161b22) -> sky/blue (+1)
  const clamped = Math.max(-1, Math.min(1, r));
  if (clamped >= 0) {
    const alpha = (0.12 + clamped * 0.72).toFixed(2);
    return `rgba(56, 189, 248, ${alpha})`;
  }
  const alpha = (0.12 + Math.abs(clamped) * 0.72).toFixed(2);
  return `rgba(244, 63, 94, ${alpha})`;
}

export function VisualAnalyticsSection({ data }: VisualAnalyticsSectionProps) {
  const { charts, overview } = data;
  const [priceMode, setPriceMode] = useState<"linear" | "log">("linear");
  const [ageMode, setAgeMode] = useState<"trend" | "cohort">("trend");
  const [usageMode, setUsageMode] = useState<"km" | "mileage">("km");
  const [brandMetric, setBrandMetric] = useState<"median" | "mean">("median");
  const [corrMethod, setCorrMethod] = useState<"pearson" | "spearman">("pearson");
  const [hoveredCell, setHoveredCell] = useState<{ row: string; col: string; val: number } | null>(
    null
  );

  const corrGrid =
    corrMethod === "pearson" ? charts.correlationMatrix.pearson : charts.correlationMatrix.spearman;
  const corrLabels = charts.correlationMatrix.labels;

  const manualPoints = charts.ageVsPrice.scatterSample.filter((p) => p.transmission === "Manual");
  const autoPoints = charts.ageVsPrice.scatterSample.filter((p) => p.transmission === "Automatic");

  const topBrandsByPrice = [...charts.brandPriceRanked.items]
    .sort((a, b) => (brandMetric === "median" ? b.median - a.median : b.mean - a.mean))
    .slice(0, 12);

  return (
    <section id="analytics" className="border-b border-white/[0.08] py-14 sm:py-16">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-sky-400">
              <Activity className="h-3.5 w-3.5" />
              Visual Analytics
            </div>
            <h2 className="mt-1 text-2xl font-semibold tracking-tight text-white">
              Interactive Market Distributions &amp; Relationships
            </h2>
          </div>
          <p className="text-xs text-zinc-400">
            8 interactive charts powered by Python-verified aggregations ({overview.cleanRows.toLocaleString()} listings)
          </p>
        </div>

        <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* 1. Car Price Distribution */}
          <div className={CARD_CLASS}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h3 className="text-sm font-semibold text-white">1. Car Selling Price Distribution</h3>
                <p className="mt-0.5 text-xs text-zinc-400">
                  {priceMode === "linear"
                    ? `Linear focus ₹0–₹30 L (${charts.priceDistribution.omittedLuxuryCount} luxury listings >₹30L in log view)`
                    : "Log-spaced price buckets across 100% of listings"}
                </p>
              </div>
              <div className="inline-flex rounded-lg border border-white/10 bg-[#07090d] p-0.5 text-[11px]">
                <button
                  type="button"
                  onClick={() => setPriceMode("linear")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    priceMode === "linear" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  ₹0–₹30L
                </button>
                <button
                  type="button"
                  onClick={() => setPriceMode("log")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    priceMode === "log" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Full Range
                </button>
              </div>
            </div>
            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={
                    priceMode === "linear"
                      ? charts.priceDistribution.linearBins
                      : charts.priceDistribution.logBins
                  }
                  margin={{ top: 8, right: 12, left: 0, bottom: 16 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                  <XAxis
                    dataKey="bucket"
                    tick={{ ...AXIS_TICK, fontSize: 10 }}
                    interval={priceMode === "linear" ? 1 : 0}
                    angle={priceMode === "linear" ? -20 : 0}
                    textAnchor={priceMode === "linear" ? "end" : "middle"}
                  />
                  <YAxis tick={AXIS_TICK} />
                  <Tooltip
                    content={
                      <CustomTooltip
                        formatter={(e) => {
                          const p = e.payload as { count?: number; sharePct?: number } | undefined;
                          return `${p?.count?.toLocaleString()} listings (${p?.sharePct}%)`;
                        }}
                      />
                    }
                  />
                  <Bar dataKey="count" name="Listings" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <ChartObservation text={charts.priceDistribution.observation} />
          </div>

          {/* 2. Cars by Brand */}
          <div className={CARD_CLASS}>
            <div>
              <h3 className="text-sm font-semibold text-white">2. Top 15 Car Brands by Listing Volume</h3>
              <p className="mt-0.5 text-xs text-zinc-400">
                Normalized from 32 total marques · Click hover for brand share &amp; median price
              </p>
            </div>
            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={charts.brandVolume.items.slice(0, 12)}
                  layout="vertical"
                  margin={{ top: 4, right: 18, left: 16, bottom: 4 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" horizontal={false} />
                  <XAxis type="number" tick={AXIS_TICK} />
                  <YAxis type="category" dataKey="brand" width={88} tick={{ ...AXIS_TICK, fontSize: 10.5 }} />
                  <Tooltip
                    content={
                      <CustomTooltip
                        formatter={(e) => {
                          const p = e.payload as { count?: number; sharePct?: number; medianPriceL?: number } | undefined;
                          return `${p?.count?.toLocaleString()} (${p?.sharePct}%) · Med ₹${p?.medianPriceL}L`;
                        }}
                      />
                    }
                  />
                  <Bar dataKey="count" name="Listings" radius={[0, 4, 4, 0]}>
                    {charts.brandVolume.items.slice(0, 12).map((item, idx) => (
                      <Cell
                        key={item.brand}
                        fill={idx === 0 ? "#0ea5e9" : idx < 4 ? "#2563eb" : "#475569"}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <ChartObservation text={charts.brandVolume.observation} />
          </div>

          {/* 3. Fuel-Type Distribution */}
          <div className={CARD_CLASS}>
            <div>
              <h3 className="text-sm font-semibold text-white">3. Fuel-Type Distribution &amp; Median Price</h3>
              <p className="mt-0.5 text-xs text-zinc-400">
                Listing count alongside median selling price (INR Lakhs) per fuel category
              </p>
            </div>
            <div className="mt-4 h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={charts.fuelDistribution.items} margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                  <XAxis dataKey="fuel" tick={AXIS_TICK} />
                  <YAxis yAxisId="left" tick={AXIS_TICK} />
                  <YAxis yAxisId="right" orientation="right" tick={AXIS_TICK} unit="L" />
                  <Tooltip
                    content={
                      <CustomTooltip
                        formatter={(e) => {
                          if (e.name === "Listings") {
                            const p = e.payload as { sharePct?: number } | undefined;
                            return `Listings: ${Number(e.value).toLocaleString()} (${p?.sharePct}%)`;
                          }
                          return `Median Price: ₹${e.value} L`;
                        }}
                      />
                    }
                  />
                  <Bar yAxisId="left" dataKey="count" name="Listings" fill="#2dd4bf" radius={[4, 4, 0, 0]} />
                  <Bar yAxisId="right" dataKey="median" name="Median Price (₹L)" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-3 grid grid-cols-4 gap-2 text-center font-mono text-[11px]">
              {charts.fuelDistribution.items.map((f) => (
                <div key={f.fuel} className="rounded-md border border-white/[0.06] bg-white/[0.02] px-2 py-1.5">
                  <div className="text-zinc-400">{f.fuel}</div>
                  <div className="font-semibold text-white">₹{f.median.toFixed(2)}L</div>
                </div>
              ))}
            </div>
            <ChartObservation text={charts.fuelDistribution.observation} />
          </div>

          {/* 4. Transmission Distribution */}
          <div className={CARD_CLASS}>
            <div>
              <h3 className="text-sm font-semibold text-white">4. Transmission Distribution &amp; Price Spread</h3>
              <p className="mt-0.5 text-xs text-zinc-400">
                Manual vs. Automatic volume share, median, mean, and IQR range (INR Lakhs)
              </p>
            </div>
            <div className="mt-4 h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={charts.transmissionDistribution.items}
                  margin={{ top: 8, right: 16, left: 0, bottom: 4 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                  <XAxis dataKey="transmission" tick={AXIS_TICK} />
                  <YAxis tick={AXIS_TICK} unit="L" />
                  <Tooltip
                    content={
                      <CustomTooltip
                        formatter={(e) => `${e.name}: ₹${e.value} L`}
                      />
                    }
                  />
                  <Bar dataKey="median" name="Median Price" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="mean" name="Mean Price" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
              {charts.transmissionDistribution.items.map((t) => (
                <div key={t.transmission} className="rounded-md border border-white/[0.06] bg-white/[0.02] px-3 py-2">
                  <div className="flex items-center justify-between font-medium text-white">
                    <span>{t.transmission}</span>
                    <span className="font-mono text-sky-300">{t.sharePct}%</span>
                  </div>
                  <div className="mt-0.5 font-mono text-[11px] text-zinc-400">
                    n={t.count.toLocaleString()} · Med age {t.medianAge}y · {t.medianPowerBhp} bhp
                  </div>
                </div>
              ))}
            </div>
            <ChartObservation
              text="Automatic cars (8.4% share) price 2.21× higher at the median than Manual cars, coinciding with newer age (4 vs. 6 yrs) and higher engine power (126.2 vs. 81.8 bhp)."
            />
          </div>

          {/* 5. Vehicle Age vs Price */}
          <div className={CARD_CLASS}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h3 className="text-sm font-semibold text-white">
                  5. Vehicle Age vs. Selling Price (r = {charts.ageVsPrice.pearsonR}, ρ = {charts.ageVsPrice.spearmanRho})
                </h3>
                <p className="mt-0.5 text-xs text-zinc-400">
                  {ageMode === "trend"
                    ? "Median price trajectory by transmission across ages 0–22 yrs"
                    : "Median & mean prices across 5 vehicle age cohorts"}
                </p>
              </div>
              <div className="inline-flex rounded-lg border border-white/10 bg-[#07090d] p-0.5 text-[11px]">
                <button
                  type="button"
                  onClick={() => setAgeMode("trend")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    ageMode === "trend" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Age Curve
                </button>
                <button
                  type="button"
                  onClick={() => setAgeMode("cohort")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    ageMode === "cohort" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Cohorts
                </button>
              </div>
            </div>
            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                {ageMode === "trend" ? (
                  <ComposedChart data={charts.ageVsPrice.trendByAge} margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                    <XAxis dataKey="age" tick={AXIS_TICK} unit="y" />
                    <YAxis tick={AXIS_TICK} unit="L" />
                    <Tooltip
                      content={
                        <CustomTooltip
                          formatter={(e) => `${e.name}: ₹${e.value ?? "N/A"} L`}
                        />
                      }
                    />
                    <Line
                      type="monotone"
                      dataKey="automaticMedian"
                      name="Automatic Median"
                      stroke="#f59e0b"
                      strokeWidth={2.5}
                      dot={{ r: 3 }}
                      connectNulls
                    />
                    <Line
                      type="monotone"
                      dataKey="manualMedian"
                      name="Manual Median"
                      stroke="#38bdf8"
                      strokeWidth={2.5}
                      dot={{ r: 3 }}
                      connectNulls
                    />
                  </ComposedChart>
                ) : (
                  <BarChart data={charts.ageVsPrice.cohorts} margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                    <XAxis dataKey="cohort" tick={AXIS_TICK} />
                    <YAxis tick={AXIS_TICK} unit="L" />
                    <Tooltip
                      content={
                        <CustomTooltip
                          formatter={(e) => `${e.name}: ₹${e.value} L`}
                        />
                      }
                    />
                    <Bar dataKey="median" name="Median Price" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="mean" name="Mean Price" fill="#2dd4bf" radius={[4, 4, 0, 0]} />
                  </BarChart>
                )}
              </ResponsiveContainer>
            </div>
            <ChartObservation text={charts.ageVsPrice.observation} />
          </div>

          {/* 6. Kilometres Driven & Mileage (kmpl) vs Price */}
          <div className={CARD_CLASS}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h3 className="text-sm font-semibold text-white">
                  6. {usageMode === "km" ? "Kilometres Driven vs. Selling Price" : "Fuel Mileage (kmpl) vs. Selling Price"}
                </h3>
                <p className="mt-0.5 text-xs text-zinc-400">
                  {usageMode === "km"
                    ? `Representative sample (n=${charts.ageVsPrice.scatterSample.length}, capped <=300k km view; r = ${charts.usageAndMileageVsPrice.kmPearsonR})`
                    : `Binned Petrol/Diesel fuel economy (n=${charts.correlationMatrix.nKmpl.toLocaleString()}; r = ${charts.usageAndMileageVsPrice.mileagePearsonR})`}
                </p>
              </div>
              <div className="inline-flex rounded-lg border border-white/10 bg-[#07090d] p-0.5 text-[11px]">
                <button
                  type="button"
                  onClick={() => setUsageMode("km")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    usageMode === "km" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Km Driven
                </button>
                <button
                  type="button"
                  onClick={() => setUsageMode("mileage")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    usageMode === "mileage" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Mileage (kmpl)
                </button>
              </div>
            </div>
            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                {usageMode === "km" ? (
                  <ScatterChart margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                    <XAxis
                      type="number"
                      dataKey="km"
                      name="Km Driven"
                      domain={[0, 300000]}
                      tickFormatter={(v) => `${Math.round(v / 1000)}k`}
                      tick={AXIS_TICK}
                    />
                    <YAxis type="number" dataKey="priceL" name="Price" unit="L" tick={AXIS_TICK} />
                    <ZAxis range={[28, 28]} />
                    <Tooltip
                      content={
                        <CustomTooltip
                          formatter={(e) => {
                            const p = e.payload as { name?: string; km?: number; priceL?: number; fuel?: string } | undefined;
                            return `${p?.name} (${p?.fuel}) · ${p?.km?.toLocaleString()} km · ₹${p?.priceL}L`;
                          }}
                        />
                      }
                    />
                    <Scatter
                      name="Manual"
                      data={manualPoints.filter((p) => p.km <= 300000)}
                      fill="#38bdf8"
                      fillOpacity={0.65}
                    />
                    <Scatter
                      name="Automatic"
                      data={autoPoints.filter((p) => p.km <= 300000)}
                      fill="#f59e0b"
                      fillOpacity={0.8}
                    />
                  </ScatterChart>
                ) : (
                  <BarChart
                    data={charts.usageAndMileageVsPrice.mileageBins}
                    margin={{ top: 8, right: 16, left: 0, bottom: 4 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                    <XAxis dataKey="bucket" tick={AXIS_TICK} />
                    <YAxis tick={AXIS_TICK} unit="L" />
                    <Tooltip
                      content={
                        <CustomTooltip
                          formatter={(e) => {
                            const p = e.payload as { count?: number } | undefined;
                            return `${e.name}: ₹${e.value} L (n=${p?.count?.toLocaleString()})`;
                          }}
                        />
                      }
                    />
                    <Bar dataKey="medianPriceL" name="Median Price" fill="#2dd4bf" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="meanPriceL" name="Mean Price" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                  </BarChart>
                )}
              </ResponsiveContainer>
            </div>
            <ChartObservation
              text={
                usageMode === "km"
                  ? charts.usageAndMileageVsPrice.kmObservation
                  : charts.usageAndMileageVsPrice.mileageObservation
              }
            />
          </div>

          {/* 7. Average / Median Price by Brand */}
          <div className={CARD_CLASS}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h3 className="text-sm font-semibold text-white">
                  7. Top 12 Brands by {brandMetric === "median" ? "Median" : "Average"} Price (n ≥ {data.meta.minBrandSample})
                </h3>
                <p className="mt-0.5 text-xs text-zinc-400">
                  Excludes small-sample luxury marques (n &lt; {data.meta.minBrandSample}) to avoid distortion
                </p>
              </div>
              <div className="inline-flex rounded-lg border border-white/10 bg-[#07090d] p-0.5 text-[11px]">
                <button
                  type="button"
                  onClick={() => setBrandMetric("median")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    brandMetric === "median" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Median
                </button>
                <button
                  type="button"
                  onClick={() => setBrandMetric("mean")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    brandMetric === "mean" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Mean
                </button>
              </div>
            </div>
            <div className="mt-4 h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={topBrandsByPrice}
                  layout="vertical"
                  margin={{ top: 4, right: 18, left: 24, bottom: 4 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" horizontal={false} />
                  <XAxis type="number" tick={AXIS_TICK} unit="L" />
                  <YAxis type="category" dataKey="brand" width={94} tick={{ ...AXIS_TICK, fontSize: 10.5 }} />
                  <Tooltip
                    content={
                      <CustomTooltip
                        formatter={(e) => {
                          const p = e.payload as { count?: number; q1?: number; q3?: number; median?: number; mean?: number } | undefined;
                          return `Med ₹${p?.median}L | Mean ₹${p?.mean}L (IQR ₹${p?.q1}–${p?.q3}L, n=${p?.count})`;
                        }}
                      />
                    }
                  />
                  <Bar
                    dataKey={brandMetric}
                    name={brandMetric === "median" ? "Median Price" : "Mean Price"}
                    radius={[0, 4, 4, 0]}
                  >
                    {topBrandsByPrice.map((item, idx) => (
                      <Cell key={item.brand} fill={idx < 3 ? "#0ea5e9" : "#2dd4bf"} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <ChartObservation text={charts.brandPriceRanked.observation} />
          </div>

          {/* 8. Interactive Correlation Heatmap */}
          <div className={CARD_CLASS}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h3 className="text-sm font-semibold text-white">
                  8. Numerical Correlation Heatmap ({corrMethod === "pearson" ? "Pearson r" : "Spearman ρ"})
                </h3>
                <p className="mt-0.5 text-xs text-zinc-400">
                  Hover any cell to inspect strength · *Mileage (kmpl) Petrol/Diesel only (n={charts.correlationMatrix.nKmpl.toLocaleString()})
                </p>
              </div>
              <div className="inline-flex rounded-lg border border-white/10 bg-[#07090d] p-0.5 text-[11px]">
                <button
                  type="button"
                  onClick={() => setCorrMethod("pearson")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    corrMethod === "pearson" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Pearson r
                </button>
                <button
                  type="button"
                  onClick={() => setCorrMethod("spearman")}
                  className={`rounded-md px-2.5 py-1 font-medium transition ${
                    corrMethod === "spearman" ? "bg-sky-500/20 text-sky-300" : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Spearman ρ
                </button>
              </div>
            </div>

            <div className="mt-4 overflow-x-auto">
              <div className="min-w-[440px]">
                <div className="grid grid-cols-[110px_repeat(7,minmax(0,1fr))] gap-1 text-[10px]">
                  <div />
                  {corrLabels.map((lbl) => (
                    <div
                      key={lbl}
                      className="truncate px-1 py-1 text-center font-medium text-zinc-400"
                      title={lbl}
                    >
                      {lbl.replace(" (bhp)", "").replace(" (CC)", "").replace(" (kmpl)*", "*")}
                    </div>
                  ))}
                  {corrLabels.map((rowLbl, rIdx) => (
                    <div key={rowLbl} className="contents">
                      <div className="flex items-center truncate pr-2 text-[10.5px] font-medium text-zinc-300" title={rowLbl}>
                        {rowLbl}
                      </div>
                      {corrLabels.map((colLbl, cIdx) => {
                        const val = corrGrid[rIdx][cIdx];
                        return (
                          <div
                            key={`${rIdx}-${cIdx}`}
                            onMouseEnter={() => setHoveredCell({ row: rowLbl, col: colLbl, val })}
                            onMouseLeave={() => setHoveredCell(null)}
                            style={{ backgroundColor: heatColor(val) }}
                            className="flex h-8 cursor-default items-center justify-center rounded font-mono text-[10.5px] font-semibold text-white transition-transform hover:scale-105 hover:ring-1 hover:ring-white/50 tabular-nums"
                          >
                            {val.toFixed(2)}
                          </div>
                        );
                      })}
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="mt-3 flex min-h-[24px] items-center justify-between text-[11px] text-zinc-400">
              <span>
                {hoveredCell
                  ? `${hoveredCell.row} × ${hoveredCell.col}: ${hoveredCell.val.toFixed(3)}`
                  : "Hover any cell for exact 3-decimal coefficient"}
              </span>
              <span className="font-mono">-1.0 (rose) · 0 · +1.0 (sky)</span>
            </div>

            <ChartObservation text={charts.correlationMatrix.observation} />
          </div>
        </div>
      </div>
    </section>
  );
}
