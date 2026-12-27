"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "./Logo";
import { ThemeButton } from "./ThemeButton";

const menuLinks = [
  { name: "New scan", address: "/" },
  { name: "My scans", address: "/scans" },
];

export function Header() {
  const currentAddress = usePathname();

  return (
    <header className="border-b border-line">
      <div className="mx-auto flex h-18 max-w-6xl items-center justify-between gap-2 px-4 sm:px-6">
        <Link href="/" className="rounded-full">
          <Logo />
        </Link>

        <nav aria-label="Main menu" className="flex rounded-full border border-line bg-card p-1 text-sm">
          {menuLinks.map((link) => {
            const isCurrentPage = link.address === currentAddress;
            const colors = isCurrentPage
              ? "bg-accent text-page"
              : "text-muted hover:text-text";

            return (
              <Link
                key={link.address}
                href={link.address}
                aria-current={isCurrentPage ? "page" : undefined}
                className={`rounded-full px-2.5 py-2 font-semibold whitespace-nowrap transition-colors sm:px-5 ${colors}`}
              >
                {link.name}
              </Link>
            );
          })}
        </nav>

        <ThemeButton />
      </div>
    </header>
  );
}
