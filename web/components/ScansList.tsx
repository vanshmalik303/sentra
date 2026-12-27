import Link from "next/link";
import { getScoreLabel, showDate, type Scan } from "@/lib/report";

export function ScansList({ scans }: { scans: Scan[] }) {
  if (scans.length === 0) {
    return (
      <div className="mt-8 rounded-xl border border-line bg-card px-6 py-14 text-center">
        <p className="text-lg font-semibold">No scans yet</p>
        <p className="mt-1 text-muted">Your reports will appear here after your first scan.</p>
        <Link
          href="/"
          className="mt-6 inline-block rounded-lg bg-accent px-5 py-2.5 text-sm font-semibold text-page"
        >
          Scan an app
        </Link>
      </div>
    );
  }

  return (
    <ul className="mt-8 divide-y divide-line rounded-xl border border-line bg-card">
      {scans.map((scan) => (
        <li key={scan.id}>
          <Link
            href={`/scans/${scan.id}`}
            className="flex items-center justify-between gap-4 px-5 py-4 hover:underline"
          >
            <div className="min-w-0">
              <p className="font-semibold wrap-anywhere">
                {scan.appName}
                {scan.id === "sample" && " (sample)"}
              </p>
              <p className="text-sm text-muted">
                Version {scan.version}, {showDate(scan.scannedAt)}
              </p>
            </div>
            <div className="shrink-0 text-right">
              <p className="font-semibold">{scan.score} out of 100</p>
              <p className="text-sm text-muted">{getScoreLabel(scan.score)}</p>
            </div>
          </Link>
        </li>
      ))}
    </ul>
  );
}
