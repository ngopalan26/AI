import Link from "next/link";

export default function Home() {
  return (
    <section className="space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-semibold">Welcome to Seva Diwali F1 Dashboard</h1>
          <p className="text-foreground/70 mt-2 max-w-prose">
            Track live sessions, review race results, and explore driver stats. Powered by OpenF1.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="badge">Beta</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link href="/live" className="rounded-lg border border-white/10 p-4 hover:bg-white/5 transition">
          <h3 className="font-medium mb-1">Live</h3>
          <p className="text-sm text-foreground/70">See live timing and session info.</p>
        </Link>
        <Link href="/races" className="rounded-lg border border-white/10 p-4 hover:bg-white/5 transition">
          <h3 className="font-medium mb-1">Races</h3>
          <p className="text-sm text-foreground/70">Browse current season race schedule and results.</p>
        </Link>
        <Link href="/drivers" className="rounded-lg border border-white/10 p-4 hover:bg-white/5 transition">
          <h3 className="font-medium mb-1">Drivers</h3>
          <p className="text-sm text-foreground/70">Explore driver list and quick stats.</p>
        </Link>
      </div>
    </section>
  );
}
