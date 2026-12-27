"use client";

import { useState } from "react";
import type { Finding, Severity } from "@/lib/report";

const severities: Severity[] = ["critical", "high", "medium", "low", "info"];

const severityColors = {
  critical: "text-danger",
  high: "text-high",
  medium: "text-medium",
  low: "text-low",
  info: "text-muted",
};

export function FindingsList({ findings }: { findings: Finding[] }) {
  const [filter, setFilter] = useState<Severity | "all">("all");

  const visibleFindings =
    filter === "all" ? findings : findings.filter((finding) => finding.severity === filter);

  if (findings.length === 0) {
    return <p className="mt-10 text-muted">No problems found by our checks.</p>;
  }

  return (
    <section className="mt-10">
      <h2 className="text-xl font-bold">Problems found</h2>

      <div className="mt-4 flex flex-wrap gap-2">
        <FilterButton
          name="all"
          count={findings.length}
          isSelected={filter === "all"}
          onClick={() => setFilter("all")}
        />
        {severities.map((severity) => {
          const count = findings.filter((finding) => finding.severity === severity).length;
          if (count === 0) return null;

          return (
            <FilterButton
              key={severity}
              name={severity}
              count={count}
              isSelected={filter === severity}
              onClick={() => setFilter(severity)}
            />
          );
        })}
      </div>

      <div className="mt-4 divide-y divide-line rounded-xl border border-line bg-card">
        {visibleFindings.map((finding) => (
          <FindingDetails key={finding.id} finding={finding} />
        ))}
      </div>
    </section>
  );
}

type FilterButtonProps = {
  name: string;
  count: number;
  isSelected: boolean;
  onClick: () => void;
};

function FilterButton({ name, count, isSelected, onClick }: FilterButtonProps) {
  const colors = isSelected
    ? "border-accent text-text"
    : "border-line text-muted hover:text-text";

  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={isSelected}
      className={`cursor-pointer rounded-lg border bg-card px-3 py-1.5 text-sm font-medium capitalize ${colors}`}
    >
      {name} {count}
    </button>
  );
}

// <details> opens and closes by itself, so we do not need any state here.
function FindingDetails({ finding }: { finding: Finding }) {
  return (
    <details className="group">
      <summary className="flex cursor-pointer list-none items-center gap-4 px-5 py-4 [&::-webkit-details-marker]:hidden">
        <span
          className={`w-16 shrink-0 text-sm font-semibold capitalize ${severityColors[finding.severity]}`}
        >
          {finding.severity}
        </span>
        <span className="flex-1 font-medium">{finding.title}</span>
        <span aria-hidden="true" className="text-muted group-open:rotate-90">
          ›
        </span>
      </summary>

      <dl className="space-y-4 px-5 pb-6 text-sm sm:pl-25">
        <Detail name="Where">{finding.affectedPart}</Detail>
        <Detail name="Proof">
          <code className="mt-1 block rounded-lg bg-page p-3">{finding.proof}</code>
        </Detail>
        <Detail name="Why it matters">{finding.whyItMatters}</Detail>
        <Detail name="How to fix it">{finding.howToFix}</Detail>
        <Detail name="OWASP group">{finding.owaspGroup}</Detail>
      </dl>
    </details>
  );
}

function Detail({ name, children }: { name: string; children: React.ReactNode }) {
  return (
    <div>
      <dt className="font-semibold">{name}</dt>
      <dd className="wrap-anywhere text-muted">{children}</dd>
    </div>
  );
}
