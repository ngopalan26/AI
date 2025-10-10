import { Card } from "../components/Card";
import type { OpenF1Session } from "@/lib/openf1";

export default async function LivePage() {
  // Minimal server component to show next session info
  // OpenF1 docs: https://openf1.org
  const res = await fetch("https://api.openf1.org/v1/sessions?year=2024&order=desc&limit=1", {
    next: { revalidate: 30 },
  });

  let session: OpenF1Session | null = null;
  if (res.ok) {
    const data: unknown = await res.json();
    if (Array.isArray(data) && data.length > 0) {
      const s = data[0] as OpenF1Session;
      session = s;
    }
  }

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-semibold">Live</h1>
      {session ? (
        <Card title={`${session.meeting_name} — ${session.session_name}`} badge={session.country_code}>
          <p className="text-sm text-foreground/70">
            {session.circuit_short_name} · {new Date(session.date_start).toLocaleString()}
          </p>
        </Card>
      ) : (
        <p className="text-foreground/70">No session data available right now.</p>
      )}
    </section>
  );
}
