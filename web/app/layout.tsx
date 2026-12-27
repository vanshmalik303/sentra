import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sentra",
  description: "Find security problems in your Android app before you release it.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
