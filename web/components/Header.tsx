"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ThemeButton } from "./ThemeButton";

const menuLinks = [
  { name: "New scan", address: "/" },
  { name: "My scans", address: "/scans" },
];

export function Header() {
  const currentAddress = usePathname();

  return (
    <header className="border-b border-line bg-card">
      <div className="mx-auto flex h-16 max-w-5xl items-center gap-4 px-4 sm:gap-8">
        <Link href="/" className="text-lg font-bold">
          Sentra
        </Link>

        <nav aria-label="Main menu" className="flex h-full flex-1 gap-4 text-sm sm:gap-6">
          {menuLinks.map((link) => {
            const isCurrentPage = link.address === currentAddress;
            const colors = isCurrentPage
              ? "border-accent text-text"
              : "border-transparent text-muted hover:text-text";

            return (
              <Link
                key={link.address}
                href={link.address}
                aria-current={isCurrentPage ? "page" : undefined}
                className={`flex items-center border-b-2 font-medium ${colors}`}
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
