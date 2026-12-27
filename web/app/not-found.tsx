import Link from "next/link";

// Next.js shows this for a wrong address, or a report that does not exist.
export default function NotFoundPage() {
  return (
    <>
      <h1 className="text-3xl font-bold tracking-tight">Page not found</h1>
      <p className="mt-4 text-muted">The address may be wrong, or the report was deleted.</p>
      <Link
        href="/"
        className="mt-6 inline-block rounded-lg bg-accent px-5 py-2.5 text-sm font-semibold text-page"
      >
        Go to Home
      </Link>
    </>
  );
}
