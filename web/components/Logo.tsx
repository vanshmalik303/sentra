// A shield with an S inside. app/icon.svg is the same drawing for the browser tab.
export function Logo() {
  return (
    <span className="flex items-center gap-2 font-display text-lg sm:gap-2.5 sm:text-xl font-bold tracking-tight">
      <svg viewBox="0 0 32 32" className="size-8" aria-hidden="true">
        <path
          d="M16 1.5 28.5 6v9.5c0 7.6-5 12.5-12.5 15-7.5-2.5-12.5-7.4-12.5-15V6z"
          className="fill-accent stroke-accent"
          strokeWidth="2"
          strokeLinejoin="round"
        />
        <path
          d="M20.5 10h-6a3 3 0 0 0 0 6h3a3 3 0 0 1 0 6h-6"
          className="fill-none stroke-page"
          strokeWidth="3.2"
          strokeLinecap="round"
        />
      </svg>
      <span className="max-[350px]:sr-only">Sentra</span>
    </span>
  );
}
