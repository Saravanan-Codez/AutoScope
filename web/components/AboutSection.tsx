import { Code2, ExternalLink, FileText, Github, Terminal } from "lucide-react";
import type { AutoScopeSummary } from "@/lib/types";

interface AboutSectionProps {
  data: AutoScopeSummary;
}

const TECH_STACK = [
  "Python 3",
  "Pandas",
  "NumPy",
  "Matplotlib",
  "Seaborn",
  "ReportLab",
  "Next.js (App Router)",
  "TypeScript",
  "Tailwind CSS",
  "Recharts",
  "Lucide Icons",
];

export function AboutSection({ data }: AboutSectionProps) {
  const { meta } = data;

  return (
    <section id="about" className="py-14 sm:py-16">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="rounded-xl border border-white/[0.08] bg-[#0d1117] p-6 lg:col-span-7">
            <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-sky-400">
              <Code2 className="h-3.5 w-3.5" />
              About the Project
            </div>
            <h2 className="mt-1 text-2xl font-semibold tracking-tight text-white">
              Reproducible Python EDA + Interactive Web Analytics
            </h2>
            <p className="mt-3 text-sm leading-relaxed text-zinc-300">
              AutoScope was built as an Exploratory Data Analysis project examining structural pricing,
              brand concentration, fuel and transmission segmentation, age depreciation, and data-quality
              issues in the Indian used-car market. The Python pipeline remains the single authoritative
              source of truth for cleaning, statistics, PDF reporting, and web JSON generation.
            </p>

            <div className="mt-5">
              <div className="text-[11px] font-semibold uppercase tracking-wider text-zinc-400">
                Technologies Used
              </div>
              <div className="mt-2.5 flex flex-wrap gap-2">
                {TECH_STACK.map((tech) => (
                  <span
                    key={tech}
                    className="rounded-md border border-white/10 bg-white/[0.03] px-2.5 py-1 font-mono text-[11px] text-zinc-300"
                  >
                    {tech}
                  </span>
                ))}
              </div>
            </div>

            <div className="mt-6 rounded-lg border border-white/[0.08] bg-[#07090d] p-4">
              <div className="flex items-center gap-2 text-xs font-medium text-zinc-300">
                <Terminal className="h-3.5 w-3.5 text-sky-400" />
                Regenerate Analysis, PDF &amp; Web JSON Locally
              </div>
              <pre className="mt-2 overflow-x-auto font-mono text-[11px] leading-relaxed text-sky-300">
                python analysis/Saravanan_Cars_EDA_Project.py --run-all --export-json
              </pre>
            </div>
          </div>

          <div className="flex flex-col justify-between gap-4 rounded-xl border border-white/[0.08] bg-[#0d1117] p-6 lg:col-span-5">
            <div>
              <h3 className="text-sm font-semibold text-white">Project Deliverables &amp; Attribution</h3>
              <dl className="mt-4 space-y-3 text-xs">
                <div className="flex justify-between gap-4 border-b border-white/[0.06] pb-2">
                  <dt className="text-zinc-400">Author</dt>
                  <dd className="font-medium text-white">{meta.studentName}</dd>
                </div>
                <div className="flex justify-between gap-4 border-b border-white/[0.06] pb-2">
                  <dt className="text-zinc-400">Batch</dt>
                  <dd className="font-medium text-zinc-200">{meta.batchLabel}</dd>
                </div>
                <div className="flex justify-between gap-4 border-b border-white/[0.06] pb-2">
                  <dt className="text-zinc-400">Live Dashboard</dt>
                  <dd>
                    <a
                      href={meta.liveUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="font-mono text-sky-300 hover:text-sky-200"
                    >
                      auto-scope-south.vercel.app
                    </a>
                  </dd>
                </div>
                <div className="flex justify-between gap-4 border-b border-white/[0.06] pb-2">
                  <dt className="text-zinc-400">Project Scope</dt>
                  <dd className="font-medium text-zinc-200">EDA-Only (No ML Model)</dd>
                </div>
                <div className="flex justify-between gap-4 border-b border-white/[0.06] pb-2">
                  <dt className="text-zinc-400">Dataset</dt>
                  <dd className="text-right text-zinc-200">{meta.datasetName}</dd>
                </div>
                <div className="flex justify-between gap-4 border-b border-white/[0.06] pb-2">
                  <dt className="text-zinc-400">Dataset License</dt>
                  <dd className="text-right text-zinc-200">{meta.license}</dd>
                </div>
                <div className="flex justify-between gap-4 border-b border-white/[0.06] pb-2">
                  <dt className="text-zinc-400">Python Script</dt>
                  <dd className="font-mono text-sky-300">analysis/Saravanan_Cars_EDA_Project.py</dd>
                </div>
                <div className="flex justify-between gap-4">
                  <dt className="text-zinc-400">Report Generated</dt>
                  <dd className="text-zinc-200">{meta.reportDate}</dd>
                </div>
              </dl>
            </div>

            <div className="flex flex-col gap-2.5 pt-2 sm:flex-row">
              <a
                href={meta.pdfPath}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-lg bg-sky-500 px-3.5 py-2 text-xs font-semibold text-slate-950 transition hover:bg-sky-400"
              >
                <FileText className="h-3.5 w-3.5" />
                Open PDF Report
              </a>
              <a
                href={meta.githubUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-lg border border-white/15 bg-white/[0.04] px-3.5 py-2 text-xs font-medium text-zinc-100 transition hover:bg-white/[0.08]"
              >
                <Github className="h-3.5 w-3.5" />
                GitHub Repo
                <ExternalLink className="h-3 w-3 opacity-70" />
              </a>
            </div>
          </div>
        </div>

        <footer className="mt-10 flex flex-col items-center justify-between gap-2 border-t border-white/[0.08] pt-6 text-[11px] text-zinc-500 sm:flex-row">
          <span>AutoScope · Exploratory Data Analysis of the Indian Used-Car Market</span>
          <span>Data attributed to CarDekho / Nehal Birla (Kaggle, ODbL)</span>
        </footer>
      </div>
    </section>
  );
}
