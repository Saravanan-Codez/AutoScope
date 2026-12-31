import { Navbar } from "@/components/Navbar";
import { OverviewSection } from "@/components/OverviewSection";
import { VisualAnalyticsSection } from "@/components/VisualAnalyticsSection";
import { DatasetExplorerSection } from "@/components/DatasetExplorerSection";
import { KeyFindingsSection } from "@/components/KeyFindingsSection";
import { MethodologySection } from "@/components/MethodologySection";
import { AboutSection } from "@/components/AboutSection";
import { edaSummary } from "@/lib/data";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-[#07090d] text-zinc-100">
      <Navbar githubUrl={edaSummary.meta.githubUrl} pdfPath={edaSummary.meta.pdfPath} />
      <main>
        <OverviewSection data={edaSummary} />
        <VisualAnalyticsSection data={edaSummary} />
        <DatasetExplorerSection meta={edaSummary.explorerMeta} />
        <KeyFindingsSection insights={edaSummary.insights} />
        <MethodologySection data={edaSummary} />
        <AboutSection data={edaSummary} />
      </main>
    </div>
  );
}
