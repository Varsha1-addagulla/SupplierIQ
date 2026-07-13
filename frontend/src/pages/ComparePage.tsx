import { useSearchParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { compareSuppliers } from "../lib/api";
import RiskBadge from "../components/RiskBadge";

export default function ComparePage() {
  const [params] = useSearchParams();
  const ids = (params.get("ids") ?? "").split(",").filter(Boolean).map(Number);

  const { data: suppliers, isLoading, error } = useQuery({
    queryKey: ["compare", ids],
    queryFn: () => compareSuppliers(ids),
    enabled: ids.length >= 2,
  });

  if (ids.length < 2) return <p className="p-8 text-slate-400 text-sm">Select 2+ suppliers to compare.</p>;
  if (isLoading) return <p className="p-8 text-slate-400 text-sm">Loading comparison...</p>;
  if (error || !suppliers) return <p className="p-8 text-red-600 text-sm">Couldn't load comparison.</p>;

  const allCaps = Array.from(new Set(suppliers.flatMap((s) => s.capabilities.map((c) => c.capability))));
  const allCerts = Array.from(new Set(suppliers.flatMap((s) => s.certifications.map((c) => c.name))));

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <Link to="/" className="text-sm text-brand-600 hover:underline">&larr; Back to search</Link>
      <h1 className="text-2xl font-bold mt-3 mb-6">Compare Suppliers</h1>

      <div className="overflow-x-auto">
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr>
              <th className="text-left p-2 text-slate-400 font-normal">Metric</th>
              {suppliers.map((s) => (
                <th key={s.supplier_id} className="text-left p-2">
                  <Link to={`/supplier/${s.supplier_id}`} className="font-semibold text-brand-700 hover:underline">
                    {s.company_name}
                  </Link>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <Row label="Risk Score" cells={suppliers.map((s) => <RiskBadge key={s.supplier_id} score={s.risk_score} />)} />
            <Row label="Industry" cells={suppliers.map((s) => s.industry ?? "—")} />
            <Row label="Location" cells={suppliers.map((s) => `${s.city}, ${s.state}`)} />
            <Row label="Employees" cells={suppliers.map((s) => s.employee_size ?? "—")} />
            <Row label="Lead Time" cells={suppliers.map((s) => `${s.lead_time_days ?? "—"} days`)} />
            <Row label="Int'l Shipping" cells={suppliers.map((s) => (s.international_shipping ? "✔" : "✘"))} />
            {allCaps.map((cap) => (
              <Row
                key={cap}
                label={cap}
                cells={suppliers.map((s) =>
                  s.capabilities.some((c) => c.capability === cap) ? "✔" : "✘"
                )}
              />
            ))}
            {allCerts.map((cert) => (
              <Row
                key={cert}
                label={cert}
                cells={suppliers.map((s) => {
                  const found = s.certifications.find((c) => c.name === cert);
                  if (!found) return "✘";
                  if (found.status === "active") return "✔ active";
                  if (found.status === "expired") return "⚠ expired";
                  return "· self-reported";
                })}
              />
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function Row({ label, cells }: { label: string; cells: React.ReactNode[] }) {
  return (
    <tr className="border-t border-slate-100">
      <td className="p-2 text-slate-500">{label}</td>
      {cells.map((c, i) => (
        <td key={i} className="p-2">{c}</td>
      ))}
    </tr>
  );
}
