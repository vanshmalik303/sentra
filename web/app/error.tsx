"use client";

// Next.js shows this when a page breaks.
export default function ErrorPage({ retry }: { retry: () => void }) {
  return (
    <div role="alert">
      <h1 className="text-3xl font-bold tracking-tight">Something went wrong</h1>
      <p className="mt-4 text-muted">We could not load this page. Please try again.</p>
      <button
        type="button"
        onClick={retry}
        className="mt-6 cursor-pointer rounded-lg bg-accent px-5 py-2.5 text-sm font-semibold text-page"
      >
        Try again
      </button>
    </div>
  );
}
