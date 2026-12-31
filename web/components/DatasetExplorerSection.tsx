"use client";

import { useEffect, useMemo, useState } from "react";
import {
  AlertCircle,
  ArrowDown,
  ArrowUp,
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  RotateCcw,
  Search,
  Table2,
} from "lucide-react";
import type { AutoScopeSummary, CarRecord } from "@/lib/types";
import { formatInrFull } from "@/lib/data";

interface DatasetExplorerSectionProps {
  meta: AutoScopeSummary["explorerMeta"];
}

type SortKey = "year" | "price" | "km" | "mileage" | "engineCc" | "powerBhp" | "seats";

export function DatasetExplorerSection({ meta }: DatasetExplorerSectionProps) {
  const [records, setRecords] = useState<CarRecord[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [query, setQuery] = useState("");
  const [brand, setBrand] = useState("ALL");
  const [fuel, setFuel] = useState("ALL");
  const [transmission, setTransmission] = useState("ALL");
  const [owner, setOwner] = useState("ALL");
  const [sellerType, setSellerType] = useState("ALL");
  const [onlyMissing, setOnlyMissing] = useState(false);
  const [onlyAnomalies, setOnlyAnomalies] = useState(false);

  const [sortKey, setSortKey] = useState<SortKey>("price");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("desc");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(15);

  useEffect(() => {
    let active = true;
    fetch("/data/records.json")
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json() as Promise<CarRecord[]>;
      })
      .then((rows) => {
        if (active) setRecords(rows);
      })
      .catch((err: unknown) => {
        if (active) {
          setLoadError(err instanceof Error ? err.message : "Failed to load dataset records.");
        }
      });
    return () => {
      active = false;
    };
  }, []);

  const filtered = useMemo(() => {
    if (!records) return [];
    const q = query.trim().toLowerCase();
    return records.filter((r) => {
      if (brand !== "ALL" && r.brand !== brand) return false;
      if (fuel !== "ALL" && r.fuel !== fuel) return false;
      if (transmission !== "ALL" && r.transmission !== transmission) return false;
      if (owner !== "ALL" && r.owner !== owner) return false;
      if (sellerType !== "ALL" && r.sellerType !== sellerType) return false;
      if (onlyAnomalies && !r.kmAnomaly) return false;
      if (
        onlyMissing &&
        r.mileage !== null &&
        r.engineCc !== null &&
        r.powerBhp !== null &&
        r.seats !== null
      ) {
        return false;
      }
      if (q && !r.name.toLowerCase().includes(q) && !r.brand.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [records, query, brand, fuel, transmission, owner, sellerType, onlyMissing, onlyAnomalies]);

  const sorted = useMemo(() => {
    const copy = [...filtered];
    copy.sort((a, b) => {
      const av = a[sortKey];
      const bv = b[sortKey];
      if (av === null && bv === null) return 0;
      if (av === null) return 1;
      if (bv === null) return -1;
      return sortDir === "asc" ? Number(av) - Number(bv) : Number(bv) - Number(av);
    });
    return copy;
  }, [filtered, sortKey, sortDir]);

  const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const pageRows = sorted.slice((safePage - 1) * pageSize, safePage * pageSize);

  const toggleSort = (key: SortKey) => {
    setPage(1);
    if (sortKey === key) {
      setSortDir((prev) => (prev === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir("desc");
    }
  };

  const resetFilters = () => {
    setQuery("");
    setBrand("ALL");
    setFuel("ALL");
    setTransmission("ALL");
    setOwner("ALL");
    setSellerType("ALL");
    setOnlyMissing(false);
    setOnlyAnomalies(false);
    setPage(1);
  };

  const SortIcon = ({ col }: { col: SortKey }) => {
    if (sortKey !== col) return <ArrowUpDown className="h-3 w-3 opacity-40" />;
    return sortDir === "asc" ? (
      <ArrowUp className="h-3 w-3 text-sky-400" />
    ) : (
      <ArrowDown className="h-3 w-3 text-sky-400" />
    );
  };

  return (
    <section id="explorer" className="border-b border-white/[0.08] py-14 sm:py-16">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-sky-400">
              <Table2 className="h-3.5 w-3.5" />
              Dataset Explorer
            </div>
            <h2 className="mt-1 text-2xl font-semibold tracking-tight text-white">
              Inspect All {meta.totalRecords.toLocaleString("en-IN")} Cleaned Vehicle Listings
            </h2>
          </div>
          <p className="text-xs text-zinc-400">
            Missing specs are displayed transparently as <span className="font-mono text-zinc-300">N/A</span> · Odometer extremes carry an <span className="text-amber-300">Outlier</span> flag
          </p>
        </div>

        {/* Filter Controls */}
        <div className="mt-6 rounded-xl border border-white/[0.08] bg-[#0d1117] p-4">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
            <div className="relative lg:col-span-2">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-zinc-500" />
              <input
                type="text"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setPage(1);
                }}
                placeholder="Search model or brand (e.g., Swift, BMW)..."
                aria-label="Search vehicle listings"
                className="w-full rounded-lg border border-white/10 bg-[#07090d] py-2 pl-9 pr-3 text-xs text-white placeholder:text-zinc-500 focus:border-sky-400/50 focus:outline-none"
              />
            </div>

            <select
              value={brand}
              onChange={(e) => {
                setBrand(e.target.value);
                setPage(1);
              }}
              aria-label="Filter by brand"
              className="rounded-lg border border-white/10 bg-[#07090d] px-3 py-2 text-xs text-zinc-200 focus:border-sky-400/50 focus:outline-none"
            >
              <option value="ALL">All Brands ({meta.brands.length})</option>
              {meta.brands.map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>

            <select
              value={fuel}
              onChange={(e) => {
                setFuel(e.target.value);
                setPage(1);
              }}
              aria-label="Filter by fuel type"
              className="rounded-lg border border-white/10 bg-[#07090d] px-3 py-2 text-xs text-zinc-200 focus:border-sky-400/50 focus:outline-none"
            >
              <option value="ALL">All Fuels</option>
              {meta.fuels.map((f) => (
                <option key={f} value={f}>
                  {f}
                </option>
              ))}
            </select>

            <select
              value={transmission}
              onChange={(e) => {
                setTransmission(e.target.value);
                setPage(1);
              }}
              aria-label="Filter by transmission"
              className="rounded-lg border border-white/10 bg-[#07090d] px-3 py-2 text-xs text-zinc-200 focus:border-sky-400/50 focus:outline-none"
            >
              <option value="ALL">All Transmissions</option>
              {meta.transmissions.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>

            <select
              value={owner}
              onChange={(e) => {
                setOwner(e.target.value);
                setPage(1);
              }}
              aria-label="Filter by owner category"
              className="rounded-lg border border-white/10 bg-[#07090d] px-3 py-2 text-xs text-zinc-200 focus:border-sky-400/50 focus:outline-none"
            >
              <option value="ALL">All Owner Tiers</option>
              {meta.owners.map((o) => (
                <option key={o} value={o}>
                  {o}
                </option>
              ))}
            </select>
          </div>

          <div className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.06] pt-3 text-xs">
            <div className="flex flex-wrap items-center gap-2">
              <select
                value={sellerType}
                onChange={(e) => {
                  setSellerType(e.target.value);
                  setPage(1);
                }}
                aria-label="Filter by seller type"
                className="rounded-md border border-white/10 bg-[#07090d] px-2.5 py-1.5 text-xs text-zinc-300 focus:border-sky-400/50 focus:outline-none"
              >
                <option value="ALL">All Seller Types</option>
                {meta.sellerTypes.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>

              <button
                type="button"
                onClick={() => {
                  setOnlyMissing((v) => !v);
                  setPage(1);
                }}
                className={`rounded-md border px-2.5 py-1.5 font-medium transition ${
                  onlyMissing
                    ? "border-sky-400/40 bg-sky-500/15 text-sky-300"
                    : "border-white/10 bg-white/[0.02] text-zinc-400 hover:text-zinc-200"
                }`}
              >
                Missing Specs Only
              </button>

              <button
                type="button"
                onClick={() => {
                  setOnlyAnomalies((v) => !v);
                  setPage(1);
                }}
                className={`rounded-md border px-2.5 py-1.5 font-medium transition ${
                  onlyAnomalies
                    ? "border-amber-400/40 bg-amber-500/15 text-amber-300"
                    : "border-white/10 bg-white/[0.02] text-zinc-400 hover:text-zinc-200"
                }`}
              >
                Odometer Outliers
              </button>

              <button
                type="button"
                onClick={resetFilters}
                className="inline-flex items-center gap-1 rounded-md border border-white/10 bg-white/[0.02] px-2.5 py-1.5 text-zinc-400 transition hover:text-white"
              >
                <RotateCcw className="h-3 w-3" />
                Reset
              </button>
            </div>

            <div className="font-mono text-[11px] text-zinc-400 tabular-nums">
              {records
                ? `Showing ${sorted.length.toLocaleString("en-IN")} of ${records.length.toLocaleString("en-IN")} listings`
                : "Loading records..."}
            </div>
          </div>
        </div>

        {/* Table */}
        <div className="mt-4 overflow-hidden rounded-xl border border-white/[0.08] bg-[#0d1117]">
          {loadError ? (
            <div className="flex items-center gap-2 p-6 text-xs text-rose-300">
              <AlertCircle className="h-4 w-4" />
              Unable to load `/data/records.json`: {loadError}
            </div>
          ) : !records ? (
            <div className="p-8 text-center font-mono text-xs text-zinc-400">
              Loading 6,926 cleaned vehicle records...
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-left text-xs">
                <thead>
                  <tr className="border-b border-white/[0.08] bg-white/[0.03] text-[11px] font-semibold uppercase tracking-wider text-zinc-400">
                    <th className="px-4 py-3">Vehicle</th>
                    <th className="px-3 py-3">
                      <button
                        type="button"
                        onClick={() => toggleSort("year")}
                        className="inline-flex items-center gap-1 hover:text-white"
                      >
                        Year <SortIcon col="year" />
                      </button>
                    </th>
                    <th className="px-3 py-3 text-right">
                      <button
                        type="button"
                        onClick={() => toggleSort("price")}
                        className="inline-flex items-center gap-1 hover:text-white"
                      >
                        Price (INR) <SortIcon col="price" />
                      </button>
                    </th>
                    <th className="px-3 py-3 text-right">
                      <button
                        type="button"
                        onClick={() => toggleSort("km")}
                        className="inline-flex items-center gap-1 hover:text-white"
                      >
                        Km Driven <SortIcon col="km" />
                      </button>
                    </th>
                    <th className="px-3 py-3">Fuel / Trans.</th>
                    <th className="px-3 py-3">Owner</th>
                    <th className="px-3 py-3 text-right">
                      <button
                        type="button"
                        onClick={() => toggleSort("mileage")}
                        className="inline-flex items-center gap-1 hover:text-white"
                      >
                        Mileage <SortIcon col="mileage" />
                      </button>
                    </th>
                    <th className="px-3 py-3 text-right">
                      <button
                        type="button"
                        onClick={() => toggleSort("engineCc")}
                        className="inline-flex items-center gap-1 hover:text-white"
                      >
                        Engine <SortIcon col="engineCc" />
                      </button>
                    </th>
                    <th className="px-4 py-3 text-right">
                      <button
                        type="button"
                        onClick={() => toggleSort("powerBhp")}
                        className="inline-flex items-center gap-1 hover:text-white"
                      >
                        Power <SortIcon col="powerBhp" />
                      </button>
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/[0.05]">
                  {pageRows.length === 0 ? (
                    <tr>
                      <td colSpan={9} className="px-4 py-8 text-center text-zinc-400">
                        No vehicle listings match the current filters.
                      </td>
                    </tr>
                  ) : (
                    pageRows.map((row) => (
                      <tr key={row.id} className="transition-colors hover:bg-white/[0.025]">
                        <td className="px-4 py-2.5">
                          <div className="font-medium text-zinc-100">{row.name}</div>
                          <div className="text-[11px] text-zinc-500">
                            {row.brand} · {row.sellerType}
                          </div>
                        </td>
                        <td className="px-3 py-2.5 font-mono text-zinc-300 tabular-nums">{row.year}</td>
                        <td className="px-3 py-2.5 text-right font-mono font-medium text-white tabular-nums">
                          {formatInrFull(row.price)}
                          <div className="text-[10px] font-normal text-zinc-500">₹{row.priceL.toFixed(2)} L</div>
                        </td>
                        <td className="px-3 py-2.5 text-right font-mono text-zinc-300 tabular-nums">
                          {row.km.toLocaleString("en-IN")}
                          {row.kmAnomaly && (
                            <span className="ml-1.5 rounded bg-amber-500/15 px-1.5 py-0.5 text-[10px] text-amber-300">
                              Outlier
                            </span>
                          )}
                        </td>
                        <td className="px-3 py-2.5 text-zinc-300">
                          <div>{row.fuel}</div>
                          <div className="text-[11px] text-zinc-500">{row.transmission}</div>
                        </td>
                        <td className="px-3 py-2.5 text-zinc-300">{row.owner}</td>
                        <td className="px-3 py-2.5 text-right font-mono tabular-nums">
                          {row.mileage !== null ? (
                            <span className="text-zinc-200">
                              {row.mileage} <span className="text-zinc-500">{row.mileageUnit}</span>
                            </span>
                          ) : (
                            <span className="rounded bg-white/[0.05] px-1.5 py-0.5 text-[10px] text-zinc-500">
                              N/A
                            </span>
                          )}
                        </td>
                        <td className="px-3 py-2.5 text-right font-mono tabular-nums">
                          {row.engineCc !== null ? (
                            <span className="text-zinc-200">{row.engineCc} CC</span>
                          ) : (
                            <span className="rounded bg-white/[0.05] px-1.5 py-0.5 text-[10px] text-zinc-500">
                              N/A
                            </span>
                          )}
                        </td>
                        <td className="px-4 py-2.5 text-right font-mono tabular-nums">
                          {row.powerBhp !== null ? (
                            <span className="text-zinc-200">{row.powerBhp} bhp</span>
                          ) : (
                            <span className="rounded bg-white/[0.05] px-1.5 py-0.5 text-[10px] text-zinc-500">
                              N/A
                            </span>
                          )}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          )}

          {/* Pagination */}
          {records && (
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.08] bg-white/[0.02] px-4 py-3 text-xs">
              <div className="flex items-center gap-2 text-zinc-400">
                <span>Rows per page:</span>
                <select
                  value={pageSize}
                  onChange={(e) => {
                    setPageSize(Number(e.target.value));
                    setPage(1);
                  }}
                  aria-label="Rows per page"
                  className="rounded border border-white/10 bg-[#07090d] px-2 py-1 font-mono text-zinc-200"
                >
                  {[15, 25, 50].map((n) => (
                    <option key={n} value={n}>
                      {n}
                    </option>
                  ))}
                </select>
              </div>

              <div className="flex items-center gap-2">
                <span className="font-mono text-[11px] text-zinc-400 tabular-nums">
                  Page {safePage} of {totalPages.toLocaleString("en-IN")}
                </span>
                <button
                  type="button"
                  disabled={safePage <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  className="inline-flex h-7 w-7 items-center justify-center rounded border border-white/10 bg-[#07090d] text-zinc-300 disabled:opacity-35 hover:bg-white/[0.06]"
                  aria-label="Previous page"
                >
                  <ChevronLeft className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  disabled={safePage >= totalPages}
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                  className="inline-flex h-7 w-7 items-center justify-center rounded border border-white/10 bg-[#07090d] text-zinc-300 disabled:opacity-35 hover:bg-white/[0.06]"
                  aria-label="Next page"
                >
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
