import type { Metadata } from "next";
import Link from "next/link";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Seva Diwali F1 Dashboard",
  description: "Live F1 sessions, races, and drivers overview",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased bg-background text-foreground`}
      >
        <header className="sticky top-0 z-50 border-b border-black/10 dark:border-white/10 bg-background/80 backdrop-blur">
          <nav className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
            <Link href="/" className="font-semibold tracking-tight">
              <span className="inline-block w-2.5 h-2.5 rounded-full bg-red-600 mr-2 align-middle" />
              Seva Diwali F1 Dashboard
            </Link>
            <div className="flex items-center gap-6 text-sm">
              <Link href="/races" className="hover:underline underline-offset-4">Races</Link>
              <Link href="/drivers" className="hover:underline underline-offset-4">Drivers</Link>
              <Link href="/live" className="hover:underline underline-offset-4">Live</Link>
            </div>
          </nav>
        </header>
        <main className="max-w-7xl mx-auto px-6 py-8">
          {children}
        </main>
        <footer className="max-w-7xl mx-auto px-6 py-8 text-xs text-foreground/70">
          <p>
            Built with Next.js. Data from
            {' '}
            <a className="hover:underline" href="https://openf1.org" target="_blank" rel="noreferrer">OpenF1</a>.
          </p>
        </footer>
      </body>
    </html>
  );
}
