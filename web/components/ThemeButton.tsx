"use client";

export function ThemeButton() {
  function changeTheme() {
    const page = document.documentElement;
    const newTheme = page.dataset.theme === "dark" ? "light" : "dark";

    page.dataset.theme = newTheme;
    localStorage.setItem("theme", newTheme);
  }

  return (
    <button
      type="button"
      onClick={changeTheme}
      aria-label="Switch between light and dark theme"
      className="cursor-pointer rounded-full border border-line bg-card p-2 sm:p-2.5 text-muted hover:text-text"
    >
      {/* A circle that is half filled */}
      <svg viewBox="0 0 24 24" className="size-5" aria-hidden="true">
        <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="2" />
        <path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor" />
      </svg>
    </button>
  );
}
