import { getScoreLabel, type Report } from "@/lib/report";
import { FindingsList } from "./FindingsList";

export function ReportView({ report }: { report: Report }) {
  const scanDate = new Date(report.scannedAt).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });

  return (
    <>
      <h1 className="text-3xl font-bold tracking-tight">{report.appName}</h1>
      <p className="mt-2 text-sm wrap-anywhere text-muted">
        {report.packageName}, version {report.version}, scanned on {scanDate}
      </p>

      <section aria-label="Score" className="mt-8 rounded-xl border border-line bg-card p-6">
        <div className="flex flex-wrap items-baseline justify-between gap-x-4">
          <p>
            <span className="text-5xl font-bold">{report.score}</span>
            <span className="text-muted"> out of 100</span>
          </p>
          <p className="text-lg font-semibold">{getScoreLabel(report.score)}</p>
        </div>
        <div className="mt-4 h-2 overflow-hidden rounded-full bg-line">
          <div className="h-full bg-accent" style={{ width: `${report.score}%` }} />
        </div>
        <p className="mt-3 text-sm text-muted">
          A higher score is safer. Each failed check takes away points once.
        </p>
      </section>

      <FindingsList findings={report.findings} />
    </>
  );
}
