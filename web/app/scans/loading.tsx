// Next.js shows this while My scans or a report is loading.
export default function Loading() {
  return (
    <div role="status">
      <span className="sr-only">Loading</span>
      <div className="h-9 w-48 animate-pulse rounded-lg bg-line" />
      <div className="mt-8 h-40 animate-pulse rounded-3xl bg-line" />
    </div>
  );
}
