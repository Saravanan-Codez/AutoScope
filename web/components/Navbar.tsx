"use client";

import { useState } from "react";
import { FileText, Github, Menu, X } from "lucide-react";

const NAV_LINKS = [
  { href: "#overview", label: "Overview" },
  { href: "#analytics", label: "Analytics" },
  { href: "#explorer", label: "Dataset Explorer" },
  { href: "#findings", label: "Findings" },
  { href: "#methodology", label: "Methodology" },
  { href: "#about", label: "About" },
];

interface NavbarProps {
  githubUrl: string;
  pdfPath: string;
}

export function Navbar({ githubUrl, pdfPath }: NavbarProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 border-b border-white/[0.08] bg-[#07090d]/80 backdrop-blur-xl">
      <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <a href="#overview" className="flex items-center gap-2.5">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-sky-400/30 bg-sky-500/10">
            <svg viewBox="0 0 64 64" fill="none" className="h-5 w-5" aria-hidden="true">
              <circle cx="32" cy="32" r="20" stroke="#1E293B" strokeWidth="3" />
              <path d="M15 32A17 17 0 0 1 49 32" stroke="#38BDF8" strokeWidth="3.5" strokeLinecap="round" />
              <rect x="20" y="34" width="6" height="13" rx="1.5" fill="#2DD4BF" />
              <rect x="29" y="26" width="6" height="21" rx="1.5" fill="#38BDF8" />
              <rect x="38" y="31" width="6" height="16" rx="1.5" fill="#60A5FA" />
              <circle cx="32" cy="15" r="2.6" fill="#38BDF8" />
            </svg>
          </span>
          <div className="flex items-center gap-2">
            <span className="text-sm font-semibold tracking-tight text-white">
              AutoScope
            </span>
            <span className="hidden rounded-full border border-white/10 bg-white/[0.04] px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider text-zinc-400 sm:inline-block">
              EDA-Only
            </span>
          </div>
        </a>

        <nav className="hidden items-center gap-1 md:flex" aria-label="Primary">
          {NAV_LINKS.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className="rounded-md px-3 py-1.5 text-xs font-medium text-zinc-400 transition-colors hover:bg-white/[0.05] hover:text-zinc-100"
            >
              {link.label}
            </a>
          ))}
        </nav>

        <div className="hidden items-center gap-2 md:flex">
          <a
            href={pdfPath}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-md border border-white/10 bg-white/[0.04] px-3 py-1.5 text-xs font-medium text-zinc-200 transition-colors hover:border-sky-400/40 hover:bg-sky-500/10 hover:text-white"
          >
            <FileText className="h-3.5 w-3.5 text-sky-400" />
            PDF Report
          </a>
          <a
            href={githubUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-md border border-white/10 bg-zinc-900 px-3 py-1.5 text-xs font-medium text-zinc-200 transition-colors hover:border-white/20 hover:bg-zinc-800"
          >
            <Github className="h-3.5 w-3.5" />
            GitHub
          </a>
        </div>

        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-white/10 text-zinc-300 hover:bg-white/[0.05] md:hidden"
          aria-label="Toggle navigation menu"
        >
          {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
        </button>
      </div>

      {mobileOpen && (
        <div className="border-t border-white/[0.08] bg-[#0a0e14] px-4 py-3 md:hidden">
          <div className="flex flex-col gap-1">
            {NAV_LINKS.map((link) => (
              <a
                key={link.href}
                href={link.href}
                onClick={() => setMobileOpen(false)}
                className="rounded-md px-3 py-2 text-sm text-zinc-300 hover:bg-white/[0.05] hover:text-white"
              >
                {link.label}
              </a>
            ))}
            <div className="mt-2 flex gap-2 border-t border-white/[0.08] pt-3">
              <a
                href={pdfPath}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-md border border-white/10 bg-white/[0.04] px-3 py-2 text-xs font-medium text-zinc-200"
              >
                <FileText className="h-3.5 w-3.5 text-sky-400" />
                PDF Report
              </a>
              <a
                href={githubUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-md border border-white/10 bg-zinc-900 px-3 py-2 text-xs font-medium text-zinc-200"
              >
                <Github className="h-3.5 w-3.5" />
                GitHub
              </a>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
