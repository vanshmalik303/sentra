import Link from "next/link";
import { getScoreLabel, severityColors } from "@/lib/report";
import { sampleReport } from "@/lib/sample-report";

// A drawn phone that shows the start of the sample report. The whole phone is a link to it.
export function SamplePhone() {
  const { appName, score, findings } = sampleReport;

  return (
    <Link
      href="/scans/sample"
      className="group relative mx-auto block w-full max-w-72 rounded-[3rem] border border-line bg-phone p-3 shadow-2xl shadow-black/25 transition-transform duration-300 hover:-translate-y-1.5 motion-reduce:transition-none"
    >
      <span aria-hidden="true" className="absolute top-28 -right-1 h-14 w-1 rounded-r bg-line" />
      <span className="relative block overflow-hidden rounded-[2.3rem] bg-card px-4 pt-3 pb-5">
        <span aria-hidden="true" className="mx-auto block h-5 w-20 rounded-full bg-phone" />
        <span
          aria-hidden="true"
          className="scan-line absolute inset-x-0 top-0 h-24 border-b-2 border-accent bg-linear-to-b from-transparent to-accent/15"
        />

        <span className="mt-5 block text-center text-sm font-medium text-muted">{appName}</span>
        <span className="relative mx-auto mt-3 block size-36">
          <svg viewBox="0 0 100 100" className="-rotate-90" aria-hidden="true">
            <circle cx="50" cy="50" r="43" className="fill-none stroke-line" strokeWidth="8" />
            <circle
              cx="50"
              cy="50"
              r="43"
              pathLength="100"
              strokeDasharray={`${score} 100`}
              className="fill-none stroke-accent"
              strokeWidth="8"
              strokeLinecap="round"
            />
          </svg>
          <span className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="font-display text-4xl font-bold">{score}</span>
            <span className="text-xs text-muted">out of 100</span>
          </span>
        </span>
        <span className="mt-2 block text-center text-sm font-semibold">{getScoreLabel(score)}</span>

        <span className="mt-5 block space-y-2">
          {findings.slice(0, 3).map((finding) => (
            <span key={finding.id} className="block rounded-2xl bg-page px-3.5 py-2.5">
              <span
                className={`block text-xs font-semibold capitalize ${severityColors[finding.severity]}`}
              >
                {finding.severity}
              </span>
              <span className="block text-sm leading-snug font-medium">{finding.title}</span>
            </span>
          ))}
        </span>

        <span className="mt-4 block rounded-full border border-line py-2.5 text-center text-sm font-semibold text-accent group-hover:border-accent">
          See the sample report
        </span>
      </span>
    </Link>
  );
}
