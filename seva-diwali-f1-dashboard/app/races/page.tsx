import { Card } from "../components/Card";
import type { OpenF1Meeting } from "@/lib/openf1";

export default async function RacesPage() {
  const res = await fetch("https://api.openf1.org/v1/meetings?year=2024&order=asc", {
    next: { revalidate: 3600 },
  });
  const meetings: OpenF1Meeting[] = res.ok ? await res.json() : [];

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-semibold">Races</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {meetings.slice(0, 12).map((m) => (
          <Card key={m.meeting_key} title={m.meeting_name} badge={m.country_code}>
            <p className="text-sm text-foreground/70">
              {m.circuit_short_name} · {new Date(m.date_start).toLocaleDateString()}
            </p>
          </Card>
        ))}
      </div>
    </section>
  );
}
