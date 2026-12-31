import summaryJson from "./generated/autoscope-summary.json";
import type { AutoScopeSummary } from "./types";

export const edaSummary: AutoScopeSummary = summaryJson as AutoScopeSummary;

export function formatInrLakhs(lakhs: number): string {
  if (lakhs >= 100) {
    return `₹${(lakhs / 100).toFixed(2)} Cr`;
  }
  return `₹${lakhs.toFixed(2)} L`;
}

export function formatInrFull(inr: number): string {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(inr);
}
