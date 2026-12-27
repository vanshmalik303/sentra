import type { Metadata } from "next";
import { Hanken_Grotesk, Sora } from "next/font/google";
import { Header } from "@/components/Header";
import "./globals.css";

const sora = Sora({ subsets: ["latin"], variable: "--font-sora" });
const hanken = Hanken_Grotesk({ subsets: ["latin"], variable: "--font-hanken" });

export const metadata: Metadata = {
  title: "Sentra",
  description: "Find security problems in your Android app before you release it.",
};

// Runs before the page is shown, so the wrong theme never flashes on the screen.
const setTheme = `
  const savedTheme = localStorage.getItem("theme");
  const computerUsesDark = matchMedia("(prefers-color-scheme: dark)").matches;
  document.documentElement.dataset.theme = savedTheme || (computerUsesDark ? "dark" : "light");
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    // The script above changes <html>, so we tell React to expect that.
    <html lang="en" className={`${sora.variable} ${hanken.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: setTheme }} />
      </head>
      <body className="min-h-screen bg-page text-text">
        <Header />
        <main className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-16">{children}</main>
      </body>
    </html>
  );
}
