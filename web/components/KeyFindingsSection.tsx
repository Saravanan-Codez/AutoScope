import { Lightbulb } from "lucide-react";
import type { InsightItem } from "@/lib/types";

interface KeyFindingsSectionProps {
  insights: InsightItem[];
}

export function KeyFindingsSection({ insights }: KeyFindingsSectionProps) {
  return (
    <section id="findings" className="border-b border-white/[0.08] py-14 sm:py-16">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-sky-400">
              <Lightbulb className="h-3.5 w-3.5" />
              Evidence-Based Findings
            </div>
            <h2 className="mt-1 text-2xl font-semibold tracking-tight text-white">
              Key Insights From the Cleaned Dataset
            </h2>
          </div>
          <p className="text-xs text-zinc-400">
            Programmatically derived from 6,926 unique listings · Correlation does not imply causation
          </p>
        </div>

        <div className="mt-7 grid grid-cols-1 gap-4 md:grid-cols-2">
          {insights.map((item) => (
            <article
              key={item.id}
              className="relative overflow-hidden rounded-xl border border-white/[0.08] bg-[#0d1117] p-5 transition-colors hover:border-white/[0.16]"
            >
              <span
                className="absolute inset-y-0 left-0 w-1"
                style={{ backgroundColor: item.accent }}
              />
              <h3 className="pl-2 text-sm font-semibold text-white">{item.title}</h3>
              <p className="mt-2 pl-2 text-xs leading-relaxed text-zinc-300">{item.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
