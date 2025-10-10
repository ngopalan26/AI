import { Card } from "../components/Card";
import type { OpenF1Driver } from "@/lib/openf1";

export default async function DriversPage() {
  const res = await fetch("https://api.openf1.org/v1/drivers?year=2024", {
    next: { revalidate: 3600 },
  });
  const drivers: OpenF1Driver[] = res.ok ? await res.json() : [];

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-semibold">Drivers</h1>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {drivers.slice(0, 18).map((d) => (
          <Card key={`${d.driver_number}-${d.full_name}`} title={d.full_name} badge={`#${d.driver_number}`}>
            <p className="text-sm text-foreground/70">{d.country_code}</p>
          </Card>
        ))}
      </div>
    </section>
  );
}
