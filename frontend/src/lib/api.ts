const API_BASE = import.meta.env.VITE_API_URL || "";

export interface SupplierSummary {
  supplier_id: number;
  company_name: string;
  industry: string | null;
  city: string | null;
  state: string | null;
  employee_size: number | null;
  year_founded: number | null;
  lead_time_days: number | null;
  risk_score: number;
}

export interface Capability { capability: string }
export interface Certification {
  name: string;
  verified: boolean;
  expiration_date: string | null;
  status: "active" | "expired" | "unverified";
}
export interface Review { review: string | null; rating: number | null; source: string | null }
export interface RiskBreakdown {
  certifications: number; reviews: number; stability: number; capabilities: number;
}

export interface SupplierDetail extends SupplierSummary {
  website: string | null;
  description: string | null;
  international_shipping: boolean | null;
  capabilities: Capability[];
  certifications: Certification[];
  reviews: Review[];
  risk_breakdown: RiskBreakdown;
  risk_notes: string[];
}

export interface SearchFilters {
  q?: string;
  state?: string;
  min_risk?: number;
  capability?: string;
  certification?: string;
}

export async function searchSuppliers(filters: SearchFilters): Promise<SupplierSummary[]> {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([k, v]) => {
    if (v !== undefined && v !== "") params.set(k, String(v));
  });
  const res = await fetch(`${API_BASE}/api/suppliers/?${params.toString()}`);
  if (!res.ok) throw new Error("Failed to search suppliers");
  return res.json();
}

export async function getSupplier(id: number): Promise<SupplierDetail> {
  const res = await fetch(`${API_BASE}/api/suppliers/${id}`);
  if (!res.ok) throw new Error("Supplier not found");
  return res.json();
}

export async function compareSuppliers(ids: number[]): Promise<SupplierDetail[]> {
  const res = await fetch(`${API_BASE}/api/suppliers/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ supplier_ids: ids }),
  });
  if (!res.ok) throw new Error("Failed to compare suppliers");
  return res.json();
}
