import { useParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { getSupplier } from "../lib/api";
import RiskBadge from "../components/RiskBadge";

const API_BASE = import.meta.env.VITE_API_URL || "";

const BREAKDOWN_MAX: Record<string, number> = {
  certifications: 35,
  reviews: 30,
  stability: 15,
  capabilities: 20,
};

export default function SupplierDetailPage() {
  const { id } = useParams();
  const { data: s, isLoading, error } = useQuery({
    queryKey: ["supplier", id],
    queryFn: () => getSupplier(Number(id)),
  });

  if (isLoading) {
    return <p className="p-8 text-slate-400 text-sm">Loading...</p>;
  }

  if (error || !s) {
    return <p className="p-8 text-red-600 text-sm">Supplier not found.</p>;
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <Link to="/" className="text-sm text-brand-600 hover:underline">
        Back to search
      </Link>

      <div className="flex items-start justify-between mt-3 mb-2">
        <div>
          <h1 className="text-2xl font-bold">{s.company_name}</h1>
          <p className="text-slate-500 text-sm">
            {s.industry} in {s.city}, {s.state}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <a href={API_BASE + "/api/suppliers/" + s.supplier_id + "/report"} download className="text-xs font-semibold border border-slate-300 rounded-md px-3 py-1.5 text-slate-600 hover:bg-slate-50">Download PDF Report</a>
          <RiskBadge score={s.risk_score} />
        </div>
      </div>

      <p className="text-slate-700 mb-6">{s.description}</p>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6 text-sm">
        <Stat label="Employees" value={s.employee_size ?? "Unknown"} />
        <Stat label="Founded" value={s.year_founded ?? "Unknown"} />
        <Stat label="Lead time" value={(s.lead_time_days ?? "Unknown") + " days"} />
        <Stat label="International shipping" value={s.international_shipping ? "Yes" : "No"} />
      </div>

      <Section title="Risk score breakdown">
        <div className="space-y-2">
          {Object.entries(s.risk_breakdown).map(([key, val]) => (
            <div key={key}>
              <div className="flex justify-between text-xs text-slate-500 mb-0.5">
                <span className="capitalize">{key}</span>
                <span>{val} / {BREAKDOWN_MAX[key]}</span>
              </div>
              <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-brand-500"
                  style={{ width: ((val / BREAKDOWN_MAX[key]) * 100) + "%" }}
                />
              </div>
            </div>
          ))}
        </div>
        {s.risk_notes.length > 0 && (
          <ul className="mt-3 text-xs text-slate-500 list-disc list-inside space-y-0.5">
            {s.risk_notes.map((n, i) => (
              <li key={i}>{n}</li>
            ))}
          </ul>
        )}
      </Section>

      <Section title="Capabilities">
        <div className="flex flex-wrap gap-2">
          {s.capabilities.map((c) => (
            <span
              key={c.capability}
              className="bg-slate-100 text-slate-700 text-xs px-2.5 py-1 rounded-full"
            >
              {c.capability}
            </span>
          ))}
        </div>
      </Section>

      <Section title="Certifications">
        <div className="flex flex-wrap gap-2">
          {s.certifications.length === 0 && (
            <span className="text-sm text-slate-400">None on file</span>
          )}
          {s.certifications.map((c) => {
            let style = "bg-amber-50 text-amber-700 border-amber-200";
            let label = "self-reported, unverified";

            if (c.status === "active") {
              style = "bg-emerald-50 text-emerald-700 border-emerald-200";
              label = "verified, active";
            } else if (c.status === "expired") {
              style = "bg-red-50 text-red-700 border-red-200";
              label = "verified, EXPIRED " + (c.expiration_date ?? "");
            }

            return (
              <span
                key={c.name}
                className={"text-xs px-2.5 py-1 rounded-full border " + style}
              >
                {c.name} {label}
              </span>
            );
          })}
        </div>
      </Section>

      <Section title="Reviews">
        {s.reviews.length === 0 && (
          <span className="text-sm text-slate-400">No reviews on file</span>
        )}
        <div className="space-y-1">
          {s.reviews.map((r, i) => (
            <div key={i} className="text-sm flex gap-2">
              <span className="font-medium">
                {r.rating ? r.rating.toFixed(1) : "?"} stars
              </span>
              <span className="text-slate-400">{r.source}</span>
            </div>
          ))}
        </div>
      </Section>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-white border border-slate-200 rounded-md p-3">
      <div className="text-slate-400 text-xs">{label}</div>
      <div className="font-semibold">{value}</div>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="mb-6">
      <h2 className="text-sm font-semibold text-slate-600 mb-2">{title}</h2>
      {children}
    </div>
  );
}
