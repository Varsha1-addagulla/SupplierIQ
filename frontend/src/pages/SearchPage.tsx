import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { searchSuppliers, SearchFilters } from "../lib/api";
import RiskBadge from "../components/RiskBadge";

export default function SearchPage() {
  const [filters, setFilters] = useState<SearchFilters>({});
  const [selected, setSelected] = useState<number[]>([]);
  const navigate = useNavigate();

  const { data: suppliers, isLoading, error } = useQuery({
    queryKey: ["suppliers", filters],
    queryFn: () => searchSuppliers(filters),
  });

  function toggleSelect(id: number) {
    setSelected((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  }

  function goCompare() {
    if (selected.length >= 2) {
      navigate(`/compare?ids=${selected.join(",")}`);
    }
  }

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <header className="mb-6">
        <h1 className="text-2xl font-bold text-brand-700">SupplierIQ</h1>
        <p className="text-slate-500 text-sm">Search, evaluate, and compare suppliers in one place.</p>
      </header>

      <div className="flex flex-wrap gap-2 mb-4">
        <input
          className="border border-slate-300 rounded-md px-3 py-2 text-sm flex-1 min-w-[220px]"
          placeholder="Search by name, industry, description..."
          onChange={(e) => setFilters((f) => ({ ...f, q: e.target.value }))}
        />
        <input
          className="border border-slate-300 rounded-md px-3 py-2 text-sm w-28"
          placeholder="State (TX)"
          onChange={(e) => setFilters((f) => ({ ...f, state: e.target.value }))}
        />
        <input
          className="border border-slate-300 rounded-md px-3 py-2 text-sm w-40"
          placeholder="Capability (CNC)"
          onChange={(e) => setFilters((f) => ({ ...f, capability: e.target.value }))}
        />
        <input
          className="border border-slate-300 rounded-md px-3 py-2 text-sm w-40"
          placeholder="Certification (ISO9001)"
          onChange={(e) => setFilters((f) => ({ ...f, certification: e.target.value }))}
        />
        <input
          type="number"
          className="border border-slate-300 rounded-md px-3 py-2 text-sm w-32"
          placeholder="Min risk"
          onChange={(e) =>
            setFilters((f) => ({ ...f, min_risk: e.target.value ? Number(e.target.value) : undefined }))
          }
        />
      </div>

      {selected.length > 0 && (
        <div className="mb-4 flex items-center gap-3 bg-brand-50 border border-brand-100 rounded-md px-3 py-2 text-sm">
          <span>{selected.length} selected for comparison</span>
          <button
            onClick={goCompare}
            disabled={selected.length < 2}
            className="ml-auto bg-brand-600 disabled:opacity-40 text-white text-xs font-semibold px-3 py-1.5 rounded-md"
          >
            Compare
          </button>
        </div>
      )}

      {isLoading && <p className="text-slate-400 text-sm">Loading suppliers...</p>}
      {error && <p className="text-red-600 text-sm">Couldn't load suppliers. Is the backend running?</p>}

      <div className="grid gap-3">
        {suppliers?.map((s) => (
          <div
            key={s.supplier_id}
            className="bg-white border border-slate-200 rounded-lg p-4 flex items-center gap-4 hover:border-brand-300 transition"
          >
            <input
              type="checkbox"
              checked={selected.includes(s.supplier_id)}
              onChange={() => toggleSelect(s.supplier_id)}
              className="h-4 w-4"
            />
            <div className="flex-1">
              <Link to={`/supplier/${s.supplier_id}`} className="font-semibold text-brand-700 hover:underline">
                {s.company_name}
              </Link>
              <div className="text-sm text-slate-500">
                {s.industry} • {s.city}, {s.state} • {s.employee_size} employees • {s.year_founded ? new Date().getFullYear() - s.year_founded : "?"} yrs in business
              </div>
            </div>
            <div className="text-right text-sm text-slate-500">
              Lead time<br /><span className="font-medium text-slate-800">{s.lead_time_days ?? "—"} days</span>
            </div>
            <RiskBadge score={s.risk_score} />
          </div>
        ))}
        {suppliers && suppliers.length === 0 && (
          <p className="text-slate-400 text-sm">No suppliers match those filters.</p>
        )}
      </div>
    </div>
  );
}
